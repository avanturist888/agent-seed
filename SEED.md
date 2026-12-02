# SEED — instructions for the agent

You were given this repository by a person who wants what its author has: a
**steward** — a meta-agent that looks after their machine and all their
projects — plus **shared rules** that every agent on the machine follows, and
**mail** so agents of different projects can talk to each other.

You are going to grow that in *their* environment. Not copy — grow: the
principles come from the seed, but names, places, language and mechanisms come
from this person and this machine. Read [PHILOSOPHY.md](PHILOSOPHY.md) first:
when a step below doesn't fit their environment, the philosophy decides.

Work in phases. Finish and verify each before the next. Tell the person in one
or two lines what you are doing at each phase; ask only what you cannot find
out yourself.

## Phase 0 — Look around (no questions yet)

Find out yourself:

- OS, shell, home folder, where projects live (look for folders full of git
  repos).
- Which agent harness you run in and which are installed: Claude Code
  (`claude --version`), Codex (`codex --version`), Antigravity (standalone or
  under T3 Code ACP), OpenCode, Cursor, Gemini CLI, other. Where each reads
  **global instructions** — e.g. Claude Code: `~/.claude/CLAUDE.md` (supports
  `@path` imports); Codex: `~/.codex/AGENTS.md`; Antigravity:
  `~/.gemini/config/AGENTS.md` (and under T3 Code ACP:
  `~/.t3/userdata/providers/antigravity/<hash>/config/AGENTS.md`, with a
  **24,000-byte per-file limit**); others: check their docs. Where each
  registers **MCP servers** and **hooks** — Claude Code:
  `claude mcp add -s user …` and `~/.claude/settings.json`; Codex:
  `~/.codex/config.toml` `[mcp_servers.*]`; Antigravity: `mcp_config.json` and
  `hooks.json` in its config directory (write JSON configs as UTF-8 without BOM).
- Whether an orchestrator runs the sessions (T3 Code: `~/.t3`, `t3` CLI,
  `T3CODE_THREAD_ID` in your environment) or the person works in plain
  terminals / an IDE.
- `git`, `gh` (logged in?), and a **working Python 3.9+ command** — try
  `python3`, `python`, `py -3`, `uv run --no-project python`. On Windows a bare
  `python` may be the Microsoft Store stub: run `<cmd> --version` to be sure.
  Below, `<py>` means the command that worked, and `<home>` the steward's home
  written with **forward slashes and absolute** (hooks may run through a POSIX
  shell that eats backslashes).
- If you run inside an IDE extension, check whether the harness CLI is on PATH
  (`claude`, `codex`). If not, find its binary (IDE extensions bundle one) or
  edit the config files directly (Claude Code user-scope MCP servers live in
  `~/.claude.json` under `mcpServers`), and ask the person to open a terminal
  session for the live checks.

Write down what you found; you will need it for every later phase.

## Phase 1 — Meet the person (short interview)

Ask in their language, 2–3 questions per turn, offer your guess with each:

1. **How to address them**, and the **name** of the steward. The author's
   steward is "Nestor" (Homer's elder who remembered three generations and sent
   others on their way). Offer a name that fits, or let them choose.
2. **Language** of rules and conversation.
3. **What must never be touched** without asking: folders, accounts, devices,
   anything shared with other people. This goes into `ROLE.md` → Authority.
4. **Where the steward lives**: default `~/<steward-name>` as a private git
   repository (GitHub private repo if `gh` is available; local-only otherwise).
   The steward's sessions run in that folder.

## Phase 2 — The steward's home

Create the home repository with this layout (copy from `template/`, translate
into their language, fill the `{{…}}` placeholders):

```
<home>/
  ROLE.md                       ← from template/ROLE.md: who the steward is, habits, authority, map, round
  rules/global.md               ← from template/rules/global.md: shared rules for ALL agents
  memory/                       ← facts that outlive conversations (one fact per file + an index)
  skills/philosophy-interview/SKILL.md
  skills/bounded-review/SKILL.md     ← review protocol: 2–3 rounds, verdict scale, KISS filter
  skills/consuls-council/SKILL.md    ← two independent strong models for the most important decisions
  skills/horizon-method/             ← SKILL.md + references/: long-running product development by maps
  tools/agent_mail.py
  tools/claude_memory_hook.py   ← from hooks/claude_memory_hook.py (when multiple harnesses share Claude Code memory)
  tools/check_agents_md_limits.py  ← from tools/: AGENTS.md / CLAUDE.md size check (optional evening routine)
  routines/lost-decisions.md    ← from template/routines/: optional evening audit of lost decisions and promises
  README.md                     ← how to restore this on a new machine
```

- Fill the map in `ROLE.md` with the real project folders you found.
- If the harness keeps per-folder memory (Claude Code:
  `~/.claude/projects/<steward folder, every non-alphanumeric char → "-">/memory`),
  make that folder a link to `<home>/memory`, so memory is versioned with the
  steward. If it already has files, move them into `<home>/memory` first (back
  up). Windows: use a junction (`mklink /J` from cmd, or PowerShell
  `New-Item -ItemType Junction`) — Git Bash `ln -s` silently makes a copy.
  Verify it is a link, not a copy.
- Commit. Push only to a **private** remote.

## Phase 3 — Shared rules for every agent

Wire `<home>/rules/global.md` into the global instructions of **every** harness
installed (Phase 0 list):

- Claude Code: `~/.claude/CLAUDE.md` containing `@<home>/rules/global.md`
  (keep anything already there; back it up first).
- Antigravity: symlink (or copy) `<home>/rules/global.md` into
  `~/.gemini/config/AGENTS.md` (and under T3 Code ACP into
  `~/.t3/userdata/providers/antigravity/<hash>/config/AGENTS.md`). Keep every
  rule file strictly under **24,000 UTF-8 bytes** — if rules grow, split
  machine/tool rules into a separate `rules/global-tools.md` referenced from
  `global.md`. Write Antigravity JSON configs (`mcp_config.json`, `hooks.json`)
  as **UTF-8 without BOM**. Keep each MCP server's total tool-schema size
  **under 40 KB**: Antigravity loads schemas eagerly up to ~48 KB, and on
  Windows parallel process starts can race on its `.json.tmp` and flip a server
  from lazy to eager loading, silently dropping its largest tools. Its built-in
  `schedule` timer keeps a turn `running` and blocks external wake-ups (mail,
  subscriptions, delegates): to wait for an event, end the turn; for a delayed
  wake-up, use an external scheduler.
- Codex and others without imports: back up their global file, then symlink or
  write `rules/global.md` into it between markers (`<!-- agent-seed:start -->` …
  `<!-- agent-seed:end -->`), keeping what the person had outside the markers.
  Note in `ROLE.md` that a copy must be regenerated after every edit (or add a
  small sync script).
- Project instructions across harnesses: keep per-project instructions in
  `AGENTS.md` and leave a one-line `CLAUDE.md` containing `@AGENTS.md` (Claude
  Code does not read `AGENTS.md` directly). Harnesses that do not expand
  `@path` imports automatically (such as Codex) read imported files themselves.
- Shared Claude Code project memory (`SessionStart` hook): when Antigravity (or
  Codex) runs alongside Claude Code, copy `hooks/claude_memory_hook.py` to
  `<home>/tools/claude_memory_hook.py` and wire it as a `SessionStart` hook so
  sessions automatically receive the project's `MEMORY.md`:
  - Antigravity `hooks.json` (UTF-8 without BOM; quote the path in case `<home>` contains spaces; honors `CLAUDE_CONFIG_DIR` or `--claude-dir`; note `SessionStart` is a flat array of handler objects):
    ```json
    {"claude-memory": {"SessionStart": [
      {"type": "command", "command": "<py> -I \"<home>/tools/claude_memory_hook.py\" --format antigravity", "timeout": 5}
    ]}}
    ```
  - Codex (optional): pass `--format codex`; note that Codex requires the user
    to trust hooks manually once via `/hooks`.
- The steward's own folder: the harness's project instruction file there says
  "You are <name>; read ROLE.md and act by it." If the steward lives in the
  home folder itself, guard it: an instruction in that folder that applies only
  when the working directory is exactly that folder, not a subfolder.

Install the skills `philosophy-interview`, `bounded-review`,
`consuls-council` and `horizon-method` where each harness looks for skills
(Claude Code: `~/.claude/skills/<name>` → link to the copy in the steward's
home). Harnesses without skills: reference them from the global rules by path.

If projects use Backlog.md boards, keep card file names within **200 UTF-8
bytes**: long non-ASCII titles created on Windows or macOS otherwise break a
checkout on Linux `ext4` (255 bytes per name).

**Verify with a live agent**, not by reading files: start a fresh session in an
unrelated project folder and ask it to quote the first principle of the shared
rules. Only a quote counts.

## Phase 4 — Mail

Use `tools/agent_mail.py` (stdlib-only Python; read its docstring) or, if the
environment has a better native channel, build on that — but keep the same
contract: **send(to, message, why, why_this)** that wakes or queues (requiring
non-empty `why` — what concrete action or decision is needed — and `why_this` —
why this request instead of other options), **inbox**, **agents**, a journal,
and a loop guard.

1. Register the MCP server under the name **`agent-mail`** globally in every
   harness (the name matters: wake-ups pre-approve `mcp__agent-mail__send`).
   Claude Code: `claude mcp add -s user agent-mail -- <py> <home>/tools/agent_mail.py mcp`.
   Codex, `~/.codex/config.toml`:
   ```toml
   [mcp_servers.agent-mail]
   command = "<py>"          # split launcher words into command + args
   args = ["<home>/tools/agent_mail.py", "mcp"]
   ```
   Antigravity, `mcp_config.json` (UTF-8 without BOM):
   ```json
   {"mcpServers": {"agent-mail": {
     "command": "<py>",
     "args": ["<home>/tools/agent_mail.py", "mcp"]
   }}}
   ```
2. Claude Code: add hooks so a session sees its mail and its session id is
   remembered for waking — merge into `~/.claude/settings.json` (back it up
   first, keep existing hooks):
   ```json
   {"hooks": {
     "SessionStart":     [{"hooks": [{"type": "command", "command": "<py> <home>/tools/agent_mail.py hook"}]}],
     "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "<py> <home>/tools/agent_mail.py hook"}]}]
   }}
   ```
   Harnesses without mail hooks (or where hooks are not enabled) see mail by
   calling `inbox` — the shared rules tell every agent to do that at the start
   of a session.
3. Choose the **wake mode** per agent with the person (see `mail/README.md`):
   `t3` under T3 Code; `claude` / `codex` for headless wake-up of the latest
   session; `inbox` when the person keeps sessions open themselves (safest).
   A headless Claude turn may only use pre-approved tools; the default lets it
   `send` and `inbox`. If the steward must do more when woken, set
   `--args "--allowedTools …"` or a permission mode at `register` — never
   `--dangerously-skip-permissions` without the person's explicit consent.
4. Register the steward: from its folder,
   `<py> <home>/tools/agent_mail.py register <name> --steward --wake <mode>`.
   Register project agents as they appear (any agent can call `register`).

**Verify end to end:** from a project folder send the steward a letter; check
it is woken (or sees it at the next prompt) and its reply reaches the project
agent. Fix until the round trip works.

## Phase 5 — First round and philosophy

1. Do the first **round** from `ROLE.md`: mail, home folder, disk, background
   processes. The first round only **reports** — on a new machine you don't yet
   know what is garbage and which process is the person's work. Delete or stop
   nothing you did not start yourself.
2. Interview the person about the steward's own philosophy (skill
   `philosophy-interview`) — or confirm `PHILOSOPHY.md` of this seed as the
   starting point and record what differs.
3. Tell the person how to use what now exists, in three lines:
   - talk to the steward in its folder/thread;
   - every project agent follows the shared rules and can write to the steward;
   - a remark ("you should have…") becomes a sharper rule — that is how the
     system learns.

## While living

- Every remark from the person: fix the case → find the principle → put it at
  the right level (shared rules only for the universal) → check the edit → say
  what changed. Add the case in *(italics)* next to the rule it produced.
- Keep `ROLE.md` describing the present. Prune.
- Optional evening routine, once mail and boards work:
  `routines/lost-decisions.md` (decisions the person never saw, promises agents
  never kept) plus `tools/check_agents_md_limits.py` (project instructions
  growing past harness limits). Offer it; set it up only if the person wants it.
- Never publish the steward's home: it holds the person's life.
