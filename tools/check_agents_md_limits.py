#!/usr/bin/env python3
"""Check AGENTS.md / CLAUDE.md sizes in project roots against a UTF-8 byte limit.

Portable, stdlib-only (Python 3.9+, Windows/macOS/Linux). Part of the optional
evening routine (template/routines/lost-decisions.md): the steward finds active
projects whose instruction files are over the limit and writes to their agents.

Harness limits on project instruction files: Antigravity 24 KB, Codex 32 KB,
Claude Code 40 KB. The default limit is the strictest one. Only files strictly
over the limit count, so a one-line `CLAUDE.md` (`@AGENTS.md`) never matters.

Projects:
  --root DIR            a project root (repeatable)
  --projects-dir DIR    a folder whose immediate subfolders are projects when
                        they hold `.git`, AGENTS.md or CLAUDE.md (repeatable;
                        hidden folders are skipped; duplicates are merged by
                        canonical path)

Activity: a project is active when its git metadata (`index`, `HEAD`,
`logs/HEAD`; worktrees with a `.git` file are followed) or any top-level file
changed within --active-days. Inactive over-limit projects are reported as
`dormant_over_limit`, not `to_notify`. --all treats every project as active.

Modes:
  (default)        scan; print JSON; never writes anything
  --mark-notified ROOT --file-bytes "AGENTS.md=31200[,CLAUDE.md=25000]"
                   record a delivered letter in the state file (atomic write)
  --prune-ok       drop state entries whose files are confirmed back under the
                   limit (or whose folder is gone); print {"pruned", "errors"}

A project already notified is notified again only after --cooldown-days or when
any over-limit file grew. A corrupt state file is an error (non-zero exit), never
silently reset. Unreadable folders or files go to `errors` and never reset the
cooldown.
"""

import argparse
import json
import os
import stat
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

DEFAULT_LIMIT = 24_000  # Antigravity, the strictest of 24 KB / 32 KB / 40 KB
DEFAULT_ACTIVE_DAYS = 7
DEFAULT_COOLDOWN_DAYS = 7
DEFAULT_MAX_NOTIFY = 0  # 0 = no cap
DEFAULT_STATE = "agents-md-limits-state.json"

FILE_NAMES = ("AGENTS.md", "CLAUDE.md")
GIT_ACTIVITY_FILES = ("index", "HEAD", os.path.join("logs", "HEAD"))
STATE_VERSION = 1


def fail(message):
    raise SystemExit(f"error: {message}")


def now_utc():
    return datetime.now(timezone.utc)


def fmt_ts(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_ts(value):
    try:
        dt = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def canonical(path):
    """Canonical absolute path used for identity and as the stored root."""
    return os.path.realpath(os.path.expanduser(path))


def state_key(root):
    return os.path.normcase(os.path.normpath(root))


def stat_path(path):
    """One stat telling confirmed absence apart from access/IO errors."""
    try:
        st = os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return "missing", None
    except OSError as exc:
        return "error", str(exc)
    if stat.S_ISDIR(st.st_mode):
        return "dir", st
    if stat.S_ISREG(st.st_mode):
        return "file", st
    return "other", st


# --- discovery ---------------------------------------------------------------

def is_project(path):
    """True when path holds a project marker; returns (matched, errors)."""
    errors = []
    for name in (".git",) + FILE_NAMES:
        mpath = os.path.join(path, name)
        kind, val = stat_path(mpath)
        if kind in ("dir", "file"):
            return True, errors
        if kind == "error":
            errors.append({"path": mpath, "error": val})
    return False, errors


def discover(roots, projects_dirs):
    """Returns ({key: canonical_root}, errors)."""
    found, errors = {}, []

    def add(path):
        root = canonical(path)
        found.setdefault(state_key(root), root)

    for root in roots:
        kind, val = stat_path(root)
        if kind == "dir":
            add(root)
        elif kind == "error":
            errors.append({"path": root, "error": val})
        else:
            errors.append({"path": root, "error": "not a directory"})
    for pdir in projects_dirs:
        try:
            entries = sorted(os.scandir(pdir), key=lambda e: e.name)
        except OSError as exc:
            errors.append({"path": pdir, "error": str(exc)})
            continue
        for entry in entries:
            if entry.name.startswith("."):
                continue
            try:
                if not entry.is_dir():
                    continue
            except OSError as exc:
                errors.append({"path": entry.path, "error": str(exc)})
                continue
            matched, merrors = is_project(entry.path)
            errors.extend(merrors)
            if matched:
                add(entry.path)
    return found, errors


# --- inspection --------------------------------------------------------------

def over_limit_files(root, limit):
    """Instruction files in root strictly over `limit` bytes; returns (files, errors)."""
    files, errors = [], []
    for name in FILE_NAMES:
        path = os.path.join(root, name)
        kind, val = stat_path(path)
        if kind == "error":
            errors.append({"path": path, "error": val})
        elif kind == "file" and val.st_size > limit:
            files.append({"name": name, "path": path,
                          "bytes": val.st_size, "over_by": val.st_size - limit})
    return files, errors


def git_dir(root):
    """The git directory of root: `.git` itself, or the target of a `gitdir:` file."""
    dot_git = os.path.join(root, ".git")
    kind, val = stat_path(dot_git)
    if kind == "error":
        return None, [{"path": dot_git, "error": val}]
    if kind == "dir":
        return dot_git, []
    if kind == "file":
        try:
            with open(dot_git, encoding="utf-8", errors="replace") as f:
                line = f.readline().strip()
        except OSError as exc:
            return None, [{"path": dot_git, "error": str(exc)}]
        if line.startswith("gitdir:"):
            target = line[len("gitdir:"):].strip()
            return os.path.normpath(os.path.join(root, target)), []
    return None, []


def last_activity(root):
    """Newest mtime of git metadata and top-level files; returns (datetime|None, errors)."""
    mtimes = []
    gdir, errors = git_dir(root)
    candidates = [os.path.join(gdir, n) for n in GIT_ACTIVITY_FILES] if gdir else []
    try:
        with os.scandir(root) as it:
            for entry in it:
                if entry.is_file():
                    candidates.append(entry.path)
    except OSError as exc:
        errors.append({"path": root, "error": str(exc)})
    for path in candidates:
        kind, val = stat_path(path)
        if kind == "file":
            mtimes.append(val.st_mtime)
        elif kind == "error":
            errors.append({"path": path, "error": val})
    if not mtimes:
        return None, errors
    return datetime.fromtimestamp(max(mtimes), timezone.utc), errors


# --- state -------------------------------------------------------------------

def read_state(path):
    """State dict; empty when the file is missing; a corrupt file is an error."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"version": STATE_VERSION, "notified": {}}
    except (OSError, UnicodeDecodeError) as exc:
        fail(f"cannot read state file {path}: {exc}")
    try:
        state = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"corrupt state file {path}: {exc}")
    if (not isinstance(state, dict) or state.get("version") != STATE_VERSION
            or not isinstance(state.get("notified"), dict)):
        fail(f"corrupt state file {path}: expected {{\"version\": 1, \"notified\": {{...}}}}")
    for key, entry in state["notified"].items():
        fb = entry.get("file_bytes") if isinstance(entry, dict) else None
        if (not isinstance(entry, dict)
                or not isinstance(entry.get("workspace_root"), str) or not entry["workspace_root"]
                or not Path(entry["workspace_root"]).is_absolute()
                or parse_ts(entry.get("notified_at")) is None
                or not isinstance(fb, dict) or not fb
                or not all(isinstance(k, str) and type(v) is int and v >= 0 for k, v in fb.items())):
            fail(f"corrupt state file {path}: bad entry {key!r}")
        if key != state_key(entry["workspace_root"]):
            fail(f"corrupt state file {path}: key {key!r} does not match "
                 f"workspace_root {entry['workspace_root']!r}")
    return state


def atomic_write_json(path, data):
    """temp file in the same folder -> fsync -> replace."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


# --- scan --------------------------------------------------------------------

def grew(files, entry):
    """True when any over-limit file is new or larger than at the last letter."""
    prev = entry["file_bytes"]
    return any(f["name"] not in prev or f["bytes"] > prev[f["name"]] for f in files)


def scan(state_path, roots=(), projects_dirs=(), limit=DEFAULT_LIMIT,
         active_days=DEFAULT_ACTIVE_DAYS, all_active=False,
         cooldown_days=DEFAULT_COOLDOWN_DAYS, max_notify=DEFAULT_MAX_NOTIFY, now=None):
    now = now or now_utc()
    notified = read_state(state_path)["notified"]
    projects, errors = discover(roots, projects_dirs)

    candidates, dormant = [], []
    active_count = suppressed = 0
    for key, root in sorted(projects.items()):
        files, ferrors = over_limit_files(root, limit)
        if ferrors:
            # Skip notification on partial instruction-file read failure so
            # marking a partial set cannot erase previous size history.
            errors.extend(ferrors)
            continue
        if not files:
            continue
        name = os.path.basename(root) or root
        max_bytes = max(f["bytes"] for f in files)
        last, aerrors = last_activity(root)
        errors.extend(aerrors)
        is_active = all_active or (last is not None
                                   and now - last <= timedelta(days=active_days))
        if not is_active:
            dormant.append({"project": name, "workspace_root": root,
                            "last_active_at": fmt_ts(last) if last else None,
                            "max_bytes": max_bytes, "files": [f["name"] for f in files]})
            continue
        active_count += 1
        entry = notified.get(key)
        if entry is None:
            reason = "new"
        elif grew(files, entry):
            reason = "grew"
        elif now - parse_ts(entry["notified_at"]) >= timedelta(days=cooldown_days):
            reason = "cooldown_expired"
        else:
            suppressed += 1
            continue
        candidates.append({"project": name, "workspace_root": root,
                           "last_active_at": fmt_ts(last) if last else None,
                           "max_bytes": max_bytes, "reason": reason, "files": files})

    candidates.sort(key=lambda c: (-c["max_bytes"], c["project"]))
    to_notify = candidates[:max_notify] if max_notify > 0 else candidates
    return {
        "checked_at": fmt_ts(now),
        "limit_bytes": limit,
        "active_days": None if all_active else active_days,
        "cooldown_days": cooldown_days,
        "max_notify": max_notify,
        "projects_checked": len(projects),
        "active_over_limit_count": active_count,
        "dormant_over_limit_count": len(dormant),
        "suppressed_cooldown_count": suppressed,
        "deferred_count": len(candidates) - len(to_notify),
        "to_notify": to_notify,
        "dormant_over_limit": dormant,
        "errors": errors,
    }


# --- state updates -----------------------------------------------------------

def parse_file_bytes(raw):
    out = {}
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        name, sep, val = part.partition("=")
        name = name.strip()
        try:
            n = int(val.strip())
        except ValueError:
            n = -1
        if not sep or not name or n < 0:
            fail(f"--file-bytes expects NAME=INT pairs, got {part!r}")
        out[name] = n
    if not out:
        fail("--file-bytes must not be empty")
    return out


def mark_notified(state_path, root, file_bytes, project=None, now=None):
    state = read_state(state_path)
    root = canonical(root)
    entry = {
        "workspace_root": root,
        "project": project or os.path.basename(root) or root,
        "notified_at": fmt_ts(now or now_utc()),
        "file_bytes": dict(file_bytes),
    }
    state["notified"][state_key(root)] = entry
    atomic_write_json(state_path, state)
    return entry


def prune_ok(state_path, limit=DEFAULT_LIMIT):
    state = read_state(state_path)
    pruned, errors = [], []
    for key, entry in list(state["notified"].items()):
        root = entry["workspace_root"]
        kind, val = stat_path(root)
        if kind == "error":
            errors.append({"path": root, "error": val})
            continue
        if kind == "dir":
            files, ferrors = over_limit_files(root, limit)
            if ferrors:
                errors.extend(ferrors)
                continue
            if files:
                continue
        pruned.append({"project": entry.get("project"), "workspace_root": root})
        del state["notified"][key]
    if pruned:
        atomic_write_json(state_path, state)
    return {"pruned": pruned, "errors": errors}


# --- cli ---------------------------------------------------------------------

def build_parser():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", action="append", default=[], metavar="DIR")
    p.add_argument("--projects-dir", action="append", default=[], metavar="DIR")
    p.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="UTF-8 bytes (default 24000)")
    p.add_argument("--active-days", type=int, default=DEFAULT_ACTIVE_DAYS)
    p.add_argument("--all", action="store_true", help="treat every project as active")
    p.add_argument("--state", default=DEFAULT_STATE, help="state file (default ./%(default)s)")
    p.add_argument("--cooldown-days", type=int, default=DEFAULT_COOLDOWN_DAYS)
    p.add_argument("--max-notify", type=int, default=DEFAULT_MAX_NOTIFY, help="0 = no cap")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--mark-notified", metavar="PROJECT_ROOT")
    mode.add_argument("--prune-ok", action="store_true")
    p.add_argument("--file-bytes", help='with --mark-notified: "AGENTS.md=31200,CLAUDE.md=25000"')
    p.add_argument("--project", help="with --mark-notified: project name")
    return p


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    if args.limit < 1:
        fail("--limit must be >= 1")
    if args.active_days < 1:
        fail("--active-days must be >= 1 (use --all to treat every project as active)")
    if args.cooldown_days < 0:
        fail("--cooldown-days must be >= 0")
    if args.max_notify < 0:
        fail("--max-notify must be >= 0")
    if (args.file_bytes or args.project) and not args.mark_notified:
        fail("--file-bytes and --project go with --mark-notified")
    if args.mark_notified:
        if not args.file_bytes:
            fail("--mark-notified requires --file-bytes (copy the pairs from to_notify[].files)")
        result = mark_notified(args.state, args.mark_notified,
                               parse_file_bytes(args.file_bytes), args.project)
    elif args.prune_ok:
        result = prune_ok(args.state, args.limit)
    else:
        if not args.root and not args.projects_dir:
            fail("give at least one --root or --projects-dir")
        result = scan(args.state, args.root, args.projects_dir, args.limit, args.active_days,
                      args.all, args.cooldown_days, args.max_notify)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
