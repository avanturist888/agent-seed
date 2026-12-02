"""Isolated unit tests for check_agents_md_limits.py (temporary folders only)."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_agents_md_limits as cam  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "check_agents_md_limits.py"
DAY = 86400


def set_age(path, days):
    t = time.time() - days * DAY
    os.utime(path, (t, t))


class LimitsTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.projects = self.base / "projects"
        self.projects.mkdir()
        self.state = self.base / "state" / "limits.json"

    def tearDown(self):
        self._tmp.cleanup()

    def make_project(self, name, agents=None, claude=None, git=True, age_days=0):
        root = self.projects / name
        root.mkdir(parents=True)
        if git:
            (root / ".git" / "logs").mkdir(parents=True)
            for rel in ("index", "HEAD", os.path.join("logs", "HEAD")):
                (root / ".git" / rel).write_text("x", encoding="utf-8")
        if agents is not None:
            (root / "AGENTS.md").write_text(agents, encoding="utf-8")
        if claude is not None:
            (root / "CLAUDE.md").write_text(claude, encoding="utf-8")
        self.age(root, age_days)
        return root

    def age(self, root, days):
        for dirpath, _dirs, files in os.walk(root):
            for f in files:
                set_age(os.path.join(dirpath, f), days)

    def scan(self, **kw):
        kw.setdefault("projects_dirs", [str(self.projects)])
        return cam.scan(str(self.state), **kw)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--state", str(self.state), *args],
                              capture_output=True, text=True, encoding="utf-8")


class ScanTests(LimitsTestCase):
    def test_over_and_under_limit(self):
        self.make_project("big", agents="a" * 25_000)
        self.make_project("small", agents="a" * 1_000, claude="@AGENTS.md\n")
        out = self.scan()
        self.assertEqual(out["projects_checked"], 2)
        self.assertEqual([p["project"] for p in out["to_notify"]], ["big"])
        f = out["to_notify"][0]["files"][0]
        self.assertEqual((f["name"], f["bytes"], f["over_by"]), ("AGENTS.md", 25_000, 1_000))
        self.assertEqual(out["to_notify"][0]["reason"], "new")

    def test_exactly_at_limit_is_ok(self):
        self.make_project("edge", agents="a" * 24_000)
        self.assertEqual(self.scan()["to_notify"], [])

    def test_limit_counts_utf8_bytes_not_characters(self):
        self.make_project("cyrillic", agents="ж" * 13_000)    # 26 000 bytes, 13 000 chars
        self.make_project("cyr-small", agents="ж" * 11_000)   # 22 000 bytes
        out = self.scan()
        self.assertEqual([p["project"] for p in out["to_notify"]], ["cyrillic"])
        self.assertEqual(out["to_notify"][0]["max_bytes"], 26_000)

    def test_both_files_reported(self):
        self.make_project("both", agents="a" * 30_000, claude="b" * 25_000)
        files = self.scan()["to_notify"][0]["files"]
        self.assertEqual({f["name"]: f["bytes"] for f in files},
                         {"AGENTS.md": 30_000, "CLAUDE.md": 25_000})

    def test_dormant_vs_active(self):
        self.make_project("old", agents="a" * 25_000, age_days=30)
        out = self.scan()
        self.assertEqual(out["to_notify"], [])
        self.assertEqual(out["dormant_over_limit_count"], 1)
        self.assertEqual(out["dormant_over_limit"][0]["project"], "old")
        out = self.scan(all_active=True)
        self.assertEqual([p["project"] for p in out["to_notify"]], ["old"])
        self.assertEqual(out["dormant_over_limit"], [])

    def test_fresh_git_metadata_makes_project_active(self):
        root = self.make_project("git-active", agents="a" * 25_000, age_days=30)
        set_age(root / ".git" / "index", 0)
        self.assertEqual([p["project"] for p in self.scan()["to_notify"]], ["git-active"])

    def test_git_worktree_file_is_followed(self):
        main = self.make_project("main", age_days=30)
        wt_meta = main / ".git" / "worktrees" / "wt"
        wt_meta.mkdir(parents=True)
        (wt_meta / "HEAD").write_text("ref: refs/heads/wt\n", encoding="utf-8")
        wt = self.projects / "wt"
        wt.mkdir()
        (wt / ".git").write_text("gitdir: ../main/.git/worktrees/wt\n", encoding="utf-8")
        (wt / "AGENTS.md").write_text("a" * 25_000, encoding="utf-8")
        self.age(wt, 30)
        self.age(wt_meta, 30)
        out = self.scan()
        self.assertEqual([p["project"] for p in out["dormant_over_limit"]], ["wt"])
        set_age(wt_meta / "HEAD", 0)
        self.assertEqual([p["project"] for p in self.scan()["to_notify"]], ["wt"])

    def test_discovery_skips_hidden_non_projects_and_dedupes(self):
        root = self.make_project("proj", agents="a" * 25_000)
        hidden = self.projects / ".hidden"
        hidden.mkdir()
        (hidden / "AGENTS.md").write_text("a" * 25_000, encoding="utf-8")
        (self.projects / "plain-folder").mkdir()
        out = self.scan(roots=[str(root)])
        self.assertEqual(out["projects_checked"], 1)
        self.assertEqual([p["project"] for p in out["to_notify"]], ["proj"])

    def test_missing_root_goes_to_errors(self):
        out = self.scan(roots=[str(self.base / "nope")], projects_dirs=[])
        self.assertEqual(out["projects_checked"], 0)
        self.assertEqual(len(out["errors"]), 1)

    def test_max_notify_caps_and_sorts_by_size(self):
        self.make_project("p1", agents="a" * 25_000)
        self.make_project("p2", agents="a" * 40_000)
        self.make_project("p3", agents="a" * 30_000)
        out = self.scan(max_notify=1)
        self.assertEqual([p["project"] for p in out["to_notify"]], ["p2"])
        self.assertEqual(out["deferred_count"], 2)
        self.assertEqual([p["project"] for p in self.scan()["to_notify"]], ["p2", "p3", "p1"])


class StateTests(LimitsTestCase):
    def test_cooldown_and_growth(self):
        root = self.make_project("big", agents="a" * 25_000)
        cam.mark_notified(str(self.state), str(root), {"AGENTS.md": 25_000})
        out = self.scan()
        self.assertEqual(out["to_notify"], [])
        self.assertEqual(out["suppressed_cooldown_count"], 1)
        later = cam.now_utc() + timedelta(days=8)
        out = self.scan(now=later, active_days=30)
        self.assertEqual(out["to_notify"][0]["reason"], "cooldown_expired")
        (root / "AGENTS.md").write_text("a" * 25_001, encoding="utf-8")
        self.assertEqual(self.scan()["to_notify"][0]["reason"], "grew")

    def test_new_over_limit_file_counts_as_growth(self):
        root = self.make_project("big", agents="a" * 25_000)
        cam.mark_notified(str(self.state), str(root), {"AGENTS.md": 25_000})
        (root / "CLAUDE.md").write_text("b" * 24_500, encoding="utf-8")
        self.assertEqual(self.scan()["to_notify"][0]["reason"], "grew")

    def test_shrunk_but_still_over_stays_suppressed(self):
        root = self.make_project("big", agents="a" * 30_000)
        cam.mark_notified(str(self.state), str(root), {"AGENTS.md": 30_000})
        (root / "AGENTS.md").write_text("a" * 26_000, encoding="utf-8")
        self.assertEqual(self.scan()["suppressed_cooldown_count"], 1)

    def test_mark_notified_cli_writes_state_atomically(self):
        root = self.make_project("big", agents="a" * 31_200, claude="b" * 25_000)
        res = self.run_cli("--mark-notified", str(root),
                           "--file-bytes", "AGENTS.md=31200,CLAUDE.md=25000", "--project", "Big")
        self.assertEqual(res.returncode, 0, res.stderr)
        state = json.loads(self.state.read_text(encoding="utf-8"))
        entry = state["notified"][cam.state_key(cam.canonical(str(root)))]
        self.assertEqual(entry["file_bytes"], {"AGENTS.md": 31_200, "CLAUDE.md": 25_000})
        self.assertEqual(entry["project"], "Big")
        self.assertEqual([p.name for p in self.state.parent.iterdir()], [self.state.name])
        self.assertEqual(self.scan()["suppressed_cooldown_count"], 1)

    def test_mark_notified_requires_valid_file_bytes(self):
        root = self.make_project("big", agents="a" * 25_000)
        self.assertNotEqual(self.run_cli("--mark-notified", str(root)).returncode, 0)
        res = self.run_cli("--mark-notified", str(root), "--file-bytes", "AGENTS.md=lots")
        self.assertNotEqual(res.returncode, 0)
        self.assertFalse(self.state.exists())

    def test_prune_ok(self):
        fixed = self.make_project("fixed", agents="a" * 25_000)
        still = self.make_project("still", agents="a" * 25_000)
        gone = self.make_project("gone", agents="a" * 25_000)
        for root in (fixed, still, gone):
            cam.mark_notified(str(self.state), str(root), {"AGENTS.md": 25_000})
        (fixed / "AGENTS.md").write_text("short", encoding="utf-8")
        for f in gone.rglob("*"):
            if f.is_file():
                f.unlink()
        for d in sorted(gone.rglob("*"), reverse=True):
            d.rmdir()
        gone.rmdir()
        res = self.run_cli("--prune-ok")
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        self.assertEqual(sorted(p["project"] for p in out["pruned"]), ["fixed", "gone"])
        self.assertEqual(out["errors"], [])
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual([e["project"] for e in state["notified"].values()], ["still"])

    def test_corrupt_state_is_a_nonzero_exit(self):
        self.make_project("big", agents="a" * 25_000)
        self.state.parent.mkdir(parents=True)
        for bad in ("{not json", '{"version": 1}', '{"version": 1, "notified": {"x": {}}}'):
            self.state.write_text(bad, encoding="utf-8")
            for args in (("--projects-dir", str(self.projects)), ("--prune-ok",)):
                res = self.run_cli(*args)
                self.assertNotEqual(res.returncode, 0, (bad, args))
                self.assertIn("corrupt state file", res.stderr)
            self.assertEqual(self.state.read_text(encoding="utf-8"), bad)

    def test_scan_cli_outputs_full_report(self):
        self.make_project("big", agents="a" * 25_000)
        res = self.run_cli("--projects-dir", str(self.projects))
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        for key in ("checked_at", "limit_bytes", "active_days", "cooldown_days", "max_notify",
                    "projects_checked", "active_over_limit_count", "dormant_over_limit_count",
                    "suppressed_cooldown_count", "deferred_count", "to_notify",
                    "dormant_over_limit", "errors"):
            self.assertIn(key, out)
        self.assertEqual(out["active_over_limit_count"], 1)
        self.assertFalse(self.state.exists(), "a scan must never write state")

    def test_scan_cli_requires_a_source(self):
        res = self.run_cli()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("--root", res.stderr)

    def test_partial_instruction_stat_error_skips_notification(self):
        proj = self.make_project("partial", agents="a" * 25000, claude="c" * 25000)
        cam.mark_notified(self.state, str(proj), {"AGENTS.md": 25000, "CLAUDE.md": 25000})
        (proj / "CLAUDE.md").write_bytes(b"c" * 26000)
        orig_stat = cam.stat_path

        def flaky_stat(p):
            if os.path.basename(p) == "AGENTS.md":
                return "error", "PermissionError: denied"
            return orig_stat(p)

        with mock.patch.object(cam, "stat_path", side_effect=flaky_stat):
            res = cam.scan(self.state, roots=[str(proj)])
        self.assertEqual(res["to_notify"], [])
        self.assertEqual(len(res["errors"]), 1)
        self.assertIn("AGENTS.md", res["errors"][0]["path"])
        # State stays intact so restored access only notifies once for the real growth.
        stored = cam.read_state(self.state)["notified"][cam.state_key(cam.canonical(str(proj)))]
        self.assertEqual(stored["file_bytes"], {"AGENTS.md": 25000, "CLAUDE.md": 25000})

    def test_relative_workspace_root_in_state_fails(self):
        bad_roots = ["relative/proj"]
        if os.name == "nt":
            bad_roots.append(r"\projects\demo")
        self.state.parent.mkdir(parents=True, exist_ok=True)
        for rel in bad_roots:
            self.state.write_text(json.dumps({
                "version": 1,
                "notified": {
                    cam.state_key(rel): {
                        "workspace_root": rel,
                        "project": "proj",
                        "notified_at": "2026-12-01T00:00:00Z",
                        "file_bytes": {"AGENTS.md": 30000},
                    }
                },
            }), encoding="utf-8")
            for args in (["--prune-ok"], ["--root", str(self.base)]):
                res = self.run_cli(*args)
                self.assertNotEqual(res.returncode, 0, msg=f"accepted {rel!r} with {args}")
                self.assertIn("corrupt state file", res.stderr)

    def test_discovery_and_git_dir_report_permission_errors(self):
        pdir = self.base / "pdir"
        proj = pdir / "locked"
        proj.mkdir(parents=True)
        orig_stat = cam.stat_path

        def deny_markers(p):
            if os.path.basename(p) in (".git", "AGENTS.md", "CLAUDE.md"):
                return "error", "PermissionError: denied"
            return orig_stat(p)

        with mock.patch.object(cam, "stat_path", side_effect=deny_markers):
            found, errs = cam.discover([], [str(pdir)])
            gdir, gerrs = cam.git_dir(str(proj))
        self.assertEqual(found, {})
        self.assertTrue(any(e["path"].endswith(".git") for e in errs))
        self.assertIsNone(gdir)
        self.assertEqual(len(gerrs), 1)
        self.assertIn(".git", gerrs[0]["path"])

    def test_canonical_uses_realpath_without_premature_abspath(self):
        with mock.patch.object(cam.os.path, "realpath", return_value="/resolved") as rp, \
                mock.patch.object(cam.os.path, "abspath", side_effect=AssertionError("must not pre-collapse ..")):
            self.assertEqual(cam.canonical("/projects/link/.."), "/resolved")
            rp.assert_called_once_with("/projects/link/..")


if __name__ == "__main__":
    unittest.main()
