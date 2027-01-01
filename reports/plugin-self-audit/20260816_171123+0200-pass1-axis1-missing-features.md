# Axis 1 — Missing Features (Pass 1)

Repo: `~/Code/EMASOFT-INTEGRATOR-AGENT/ai-maestro-integrator-agent`
Method: read every doc-level claim (README.md, SKILL.md files, agent .md files,
`.agent.toml`, `hooks/hooks.json`) and verify against the shipped tree. DISCOVERY ONLY,
no fixes made.

---

## C1 — `commands/create-issue-tasks.md` referenced but the file does not exist; `commands/` is empty

**Claim:** `skills/amia-kanban-orchestration/references/detailed-guide.md:47-49`:
```
## Command Integration: /create-issue-tasks

The `/create-issue-tasks` command creates Claude Tasks checklists for handling issues. See the full command documentation at:
`${CLAUDE_PLUGIN_ROOT}/commands/create-issue-tasks.md`
```
The same file also documents usage syntax `/create-issue-tasks <CATEGORY> <REPORTER> <MODULE> "<TITLE>" ["<DESCRIPTION>"]` a few lines below.

**What I looked for:** the file `commands/create-issue-tasks.md`, and any file under `commands/` at all.

**Commands run:**
```bash
ls -la commands/
# -> total 0 (directory exists, completely empty)
find . -iname "create-issue-tasks*" -not -path './.git/*'
# -> no output
```

**Result:** `commands/` directory exists but contains zero files. The `/create-issue-tasks`
slash command documented in the skill reference is entirely absent from the plugin — no
`commands/*.md` file defines it, and `ai-maestro-integrator-agent.agent.toml` confirms this
is not an oversight of the audit: `[commands] recommended = []`. The command is documented
as a real, invokable capability with a concrete usage example, but ships nothing.

---

## C2 — README's "Non-Standard Directories" table lists `rules/` which does not exist

**Claim:** `README.md:132-139` ("Non-Standard Directories" table):
```
| `rules/` | Plugin rules |
```

**What I looked for:** a top-level `rules/` directory.

**Commands run:**
```bash
find . -maxdepth 1 -iname "rules*" -not -path './.git*'
# -> no output (only README.md:137 matches the grep for "rules/")
```

**Result:** No `rules/` directory exists anywhere in the tree. Corroborating evidence that
this is a real removal, not a mis-documentation from day one: `.github/workflows/validate.yml`
still lists `rules/**` in its trigger `paths:` filter (lines 6-14), meaning the CI workflow
and the README both still assume a `rules/` directory that has since been deleted from the
repo without those references being updated.

---

## C3 — `amia-session-memory` referenced in the shipped main agent, but the skill was removed and its documented replacement doesn't exist either

**Claim:** `agents/ai-maestro-integrator-agent-main-agent.md:299`:
```
INTEGRATOR ships **no per-plugin memory skills** — memory is the global janitor
system, not a plugin reimplementation. (Distinct from `amia-session-memory`, which restores
transcript/session context — a different concern, and an allowed per-plugin skill.)
```
This sentence presents `amia-session-memory` as a currently "allowed per-plugin skill" that
exists and does something distinct from the janitor memory system.

**What I looked for:** `skills/amia-session-memory/` directory; and (per
`reports/memory-retire/20260616_165628+0200-retire-amia-session-memory.md`, which claims the
skill was migrated to a replacement pair) `skills/integrator-memory-recall/` and
`skills/integrator-memory-write/`.

**Commands run:**
```bash
find . -maxdepth 2 -iname "*session-memory*" -not -path './.git/*' -not -path './.claude/worktrees/*'
# -> no output
ls skills/ | grep -i memory
# -> no output
grep -rln "integrator-memory-recall\|integrator-memory-write" --include="*.md" --include="*.toml" . 2>/dev/null | grep -v '\.git/'
# -> no output
```

**Result:** `skills/amia-session-memory/` does not exist in the current tree (a copy exists
only inside the stale `./.claude/worktrees/rck-9d0f9b/` worktree, which is not part of the
shipped plugin). The in-repo `reports/memory-retire/...md` states the skill was migrated to
`integrator-memory-recall` + `integrator-memory-write`, but **neither of those skill
directories exist anywhere in the tree**, nor are they mentioned in README.md,
`ai-maestro-integrator-agent.agent.toml`, or any agent `.md`. Net effect: the plugin's own
main-agent prompt tells the agent that a session/transcript-restoring skill
(`amia-session-memory`) is "allowed" and available, but no such skill (nor its claimed
replacement) ships in the plugin.

---

## C4 — README claims "All 60+ scripts support `--output-file <path>`"; several skill scripts have no such flag

**Claim:** `README.md:147`:
```
All 60+ scripts support `--output-file <path>` to write full JSON to a file and print only a
summary to stdout, minimizing token consumption.
```

**What I looked for:** every `scripts/*.py` file under every `skills/*/scripts/` directory,
checked for the literal flag `--output-file`.

**Commands run:**
```bash
find skills -name "*.py" -path "*/scripts/*" | wc -l
# -> 70
grep -L "output-file\|output_file" $(cat /tmp/allscripts.txt) 2>/dev/null | wc -l
# -> 14
grep -l -- "--output-file" $(cat /tmp/allscripts.txt) 2>/dev/null | wc -l
# -> 54
```

**Result:** Only 54 of the 70 skill scripts (77%) actually implement `--output-file`. 14
scripts have neither the string `--output-file` nor `output_file` anywhere in their source.
Two spot-checked examples:
- `skills/amia-github-issue-operations/scripts/amia_ensure_label.py` — emits JSON to stdout
  via `print(json.dumps(result, indent=2))` (line 109) but its argparse only defines
  `--repo` and `--label`; no output-file option exists at all.
- `skills/amia-code-review-patterns/scripts/deep_dive_calculator.py` — does support writing
  JSON to a file, but the flag is named `--output` (line 367), not `--output-file` as the
  README's blanket claim states.
Full list of the 14 non-conforming scripts saved during the audit (not re-pasted here to
keep the report greppable); re-derivable with the two commands above.

---

## Candidates checked and found VALID (no finding)

- All `references/*.md` files linked from every `skills/*/SKILL.md` exist on disk (checked
  all 19 skill directories) — zero missing.
- All `scripts/*.py` files linked from every `skills/*/SKILL.md` exist on disk — zero
  missing.
- All 3 hooks in `hooks/hooks.json` (`amia-branch-protection`, `amia-issue-closure-gate`,
  `amia-stop-check`) have their backing scripts present (`scripts/amia_pre_push_hook.py`,
  `scripts/amia_pre_issue_close_hook.py`, `scripts/amia_stop_hook.py`) and all three read
  hook data from `sys.stdin`, matching the `hooks/hooks.json` description's claim
  ("Hook data is passed via stdin as JSON; scripts read from stdin, not env vars").
- All 11 agents listed in README's Agents table exist under `agents/*.md`.
- `docs/AGENT_OPERATIONS.md`'s two other `${CLAUDE_PLUGIN_ROOT}/...` path references
  (`skills/amia-code-review-patterns/...`, `scripts/amia_unicode_compliance.py`) resolve to
  real files.
- `tests/`, `shared/`, `git-hooks/` (the other three "Non-Standard Directories" README
  entries besides `rules/`) all exist with real content matching their described purpose.

## Low-confidence / minor candidate (not elevated to a numbered finding)

- `amia-prrd-trdd-kanban` skill is used in `agents/ai-maestro-integrator-agent-main-agent.md`
  (`auto_skills:` list and body table) and documented in README, but is **absent** from
  `ai-maestro-integrator-agent.agent.toml`'s `[skills]` primary/secondary/specialized lists
  (which otherwise enumerate all 19 skill directories minus this one — 18 listed). The skill
  itself exists and is fully wired into the main agent's own prompt, so this looks like a
  metadata omission in the `.agent.toml` manifest rather than an actually-missing capability.
  Flagged for visibility, not counted as a numbered finding since nothing is functionally
  absent.

## NOT VERIFIED

- README.md:160 claims `Current status: 0 CRITICAL, 0 MAJOR, 0 MINOR, 0 NIT issues` from
  `cpv-remote-validate`. This requires running the external CPV validator
  (`uvx --from git+https://github.com/Emasoft/claude-plugins-validation cpv-remote-validate`),
  which was out of scope for a static discovery pass (network + external tool invocation).
  NOT VERIFIED — neither confirmed nor refuted.
- Did not exhaustively diff every `docs/*.md` file's prose against the tree (only
  `AGENT_OPERATIONS.md` and `FULL_PROJECT_WORKFLOW.md` were spot-checked for dangling
  `commands/`, `session-memory` references). Other docs (`docs/*.md` beyond those two) were
  not individually walked claim-by-claim. NOT VERIFIED for any additional missing-feature
  claims they might contain.
