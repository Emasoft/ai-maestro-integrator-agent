# Delegation plan — align plugin to Claude Code 2.1.233 → 2.1.240

Gate: **OPEN** — 4 units, ~9 files.

Scope was collapsed by two verified facts:
- `design/archived/TRDD-…-YSB9Y4AM-align-to-claude-code-2.1.232.md` already aligned this
  plugin through **2.1.232**. Real delta = **2.1.233 → 2.1.240**.
- `git grep SendMessage|ListAgents` = **0 tracked hits** (messaging runs through the frozen
  `amp-*` CLIs, TRDD-TNZ8RCOE). Kills every cross-session-messaging changelog axis.

Also verified N/A (do not re-investigate): no `.mcp.json`, no `.worktreeinclude`, no
`.claude-plugin/marketplace.json`, no tracked `.claude/`, no `anthropic` SDK dep, no
`claude -p` in CI, no sandbox/permission settings, no UTF-8 BOM, no skill-name collision
with bundled `/review`/`/checkup`, no `subprocess` call to the `claude` CLI.

## THE LOAD-BEARING DISTINCTION — every worker must honor it

"Claude Tasks" means **two different things** in this repo:

- **(a) on-disk `.claude/tasks/` JSON convention** — `scripts/amia_stop_hook.py::check_claude_tasks()`
  reads a directory of status files. **Independent of the removed tools. DO NOT TOUCH.**
- **(b) Claude Code's todo tools** — `TaskCreate` / `TaskGet` / `TaskUpdate` / `TaskList` /
  `TodoWrite`. **Removed in 2.1.233 on Opus 4.8, Sonnet 5, Fable 5, Mythos 5+.** This repo's
  agents pin `model: sonnet` and `model: opus`, so these calls are dead. **REMOVE.**

A blanket "Claude Tasks" purge is WRONG and would break the Stop hook.

Second fact: `TaskList API` as used in `github-sync-procedure.md` is **fabricated** — the real
`TaskList` listed session todos, it never accepted issue-body text. GitHub issue checklists are
plain markdown `- [ ]` / `- [x]`; parsing them needs **no tool at all**. Prefer deletion /
plain-markdown wording over swapping in another tool name.

| # | Unit | Files (mine) | Worker | Acceptance | Status |
|---|------|--------------|--------|------------|--------|
| 1 | Purge dead todo-tool calls from the sync procedure | `skills/amia-github-projects-sync/references/github-sync-procedure.md` (§1.4.3 L149-158, §1.8 L338-364, §1.11 L496-518) | worker-1 | `git grep -nE 'Task(Create\|Update\|List\|Get)\|TodoWrite' -- <file>` = 0; checklist parsing described as plain `- [ ]`/`- [x]` markdown; no new tool introduced | pending |
| 2 | Purge dead todo-tool calls from the sibling refs + agent | `skills/amia-github-projects-sync/references/skill-integrations.md` (L284-292), `agents/amia-github-sync.md` (L56, L157) | worker-2 | same grep = 0 on both files; `agents/amia-github-sync.md` TOC line matches the retitled §1.4.3 from unit 1 | pending |
| 3 | Classify the 5 remaining "Claude Tasks" files as (a) or (b); fix any (b) | as below | coordinator (inline) | every hit classified; zero (b) hits remain; zero (a) hits altered | **verified** |
| 4 | Installer audit for 2.1.238/239 | `scripts/claude-plugin-install.py` | worker-4 | verdict on `headersHelper`, `name@synced`, `metadata.pluginRoot` | **verified** (audit) |
| 5 | FIX the ownership gate in `do_uninstall` | `scripts/claude-plugin-install.py` (L2244-2309) | worker-5 | `--uninstall x@synced` exits non-zero and writes NOTHING to settings.local.json; the half-removed-install cleanup path still works | pending |
| 6 | Test plumbing + ownership-gate test | `tests/_table_runner.py`, `tests/test_marketplace_source_types.py`, `tests/test_uninstall_ownership_gate.py` (new) | worker-6 | loader hoisted, no jscpd duplication; new test fails before unit 5's fix and passes after; full suite still green | pending (after 5) |
| 7 | Compat-floor decision | `README.md` (L107-113), `.claude-plugin/plugin.json` description | coordinator | decision stated with evidence | blocked on advisor Q-D |

Units 1-4 own disjoint files. No worktrees needed — no two workers share a file.

## Adversarial review — corrections it forced

An adversarial review fork audited claims C1-C9. Three landed.

**C7 — I over-claimed, then settled it properly.** I marked "2.1.233 removed the todo tools"
as VERIFIED when it was only INFERRED from changelog prose — while TRDD-YSB9Y4AM's own recorded
lesson ("read the binary instead of the changelog"), a file I had read minutes earlier, says
exactly not to. First probe was also a proxy: `strings` on the 2.1.240 binary shows `TaskCreate`
x56, `TaskList` x42, `TodoWrite` x33, `CLAUDE_CODE_ENABLE_TODO_TOOLS` x3 — the symbols are
present, because the tools must still serve older models and the restore flag. Availability is
**model-gated at runtime**, so symbol presence proves nothing.

**Settled by observing the runtime surface:** a `general-purpose` agent (unrestricted tools `*`)
pinned to `model: sonnet` reports `MODEL: claude-sonnet-5` and NO to all five of TaskCreate /
TaskGet / TaskUpdate / TaskList / TodoWrite. `CLAUDE_CODE_ENABLE_TODO_TOOLS` is unset; this
Opus 5 session also lacks them. **Units 1-2 stand, now on evidence.**
(A restricted-tool agent like `micro-worker` would have been a false negative here — its tool
list is capped by its own definition, not by model gating.)

**C8 — a real bug I had wrongly filed as "no change needed".** I proved
`check_claude_tasks()` does not CALL the removed tools and stopped there; I never asked who
WRITES `<project>/.claude/tasks/*.json`. Answer: **nothing does.** No writer in this repo, no
such dir in this project (it tracks no `.claude/` at all), `~/.claude/tasks/` holds 0 json files
and `~/.claude/todos/` holds 0 — and `get_project_root()` never looks at `$HOME` anyway. The
`{id, status, description|title}` shape matches no format Claude Code produces. So Stop-hook
**Check 3 of 4 is inert and always returned `[]` — dead from birth, not a 2.1.233 regression.**
Same fabrication smell as the `TaskList API`.
OUT OF SCOPE for this alignment job (it predates 2.1.233 and is unrelated to any CC change) —
**file it as its own TRDD, do not drive-by fix it.** Note the irony: this project's real task
board is `design/tasks/`, which a working Check 3 would arguably read.

**C5 addendum — an unstated contract change, now stated.** The gate sits before the `--dry-run`
return, so `--dry-run --uninstall <unowned>` exits 1 where it previously printed
"would uninstall" and exited 0. Deliberate — a dry run must predict the real outcome — and now
documented at the change site.

**C2 — my claim held.** `main()` L3200-3201 routes `args.uninstall` straight into
`do_uninstall` with no pre-filter, so `x@synced` does reach the mutating path.

**C1 — outstanding.** `ruff check <onefile>` + `mypy <onefile>` is not this repo's gate
(`.mega-linter.yml`: ruff + mypy + markdownlint + jscpd), and a module *import* proves the file
PARSES, not that `do_uninstall` behaves. **Do not commit until unit 6 lands green with its
non-vacuity number.**

## Adversarial review #2 — I swapped one proxy for a better-dressed proxy

**D1 — not settled, and I will stop claiming it is.** I replaced "the changelog says" with
"a Sonnet agent says", and both are *text about* the thing. The follow-up probe (attempt a real
`TodoWrite` call so the harness errors) returned `COULD-NOT-EMIT` — the model declined to emit
rather than emitting, so no platform testimony was produced; a model cannot be made to emit a
tool it was never given. Reading the binary's gate also failed: the flag sits in an alphabetical
env-var table and the bundle is minified onto single lines, so `strings` adjacency shows nothing.

Honest standing:
- **OBSERVED:** this Opus 5 session's own harness-provided tool list has none of the five.
- **OBSERVED:** `CLAUDE_CODE_ENABLE_TODO_TOOLS` exists in the 2.1.240 binary, and is unset here.
- **TESTIMONY (x2):** two `model: sonnet` agents report they lack the tools.

**Why units 1-2 proceed anyway:** the `TaskList API` in `github-sync-procedure.md` is
**fabricated** — documented as parsing GitHub issue-body text, which the real `TaskList` never
did. That half needs deleting regardless of any gating question. The `TaskCreate`/`TaskUpdate`/
`TodoWrite` half rests on directly observed absence for Opus 5 plus convergent evidence for
Sonnet 5. Not certainty; stated as such.

**D3 — over-claimed, retracted.** "No writer in THIS repo" + "empty on THIS machine TODAY" does
not yield "dead from birth". `git log -S '.claude/tasks'` returns only two path-rename commits —
no writer has ever existed **in this repo's history** — but this is an ai-maestro *fleet* plugin
and an external writer cannot be excluded from inside this repo alone.
**Corrected claim: Stop-hook Check 3 is INERT HERE AND NOW, with no writer in this repo's
history.** Still worth its own TRDD; the history claim is not.

**D5 — now verified by inventory, not by argument.** `git grep -- '--uninstall'` finds **zero**
callers outside the installer itself, and no `--dry-run --uninstall` anywhere in
`.github/`, `scripts/`, `hooks/`, `tests/`, or the git hooks. The exit-code flip breaks no
known caller.

**D7 — reasoning, not verified.** Labelled as such. (It did hold up in practice: the probe I ran
used `general-purpose` with tools `*` precisely to avoid the capped-tool-list false negative.)

**C1/D6 — CLOSED, and it caught one more proxy.** I nearly gated on `ruff format --check`, which
**CI does not run**: `.mega-linter.yml` sets `PYTHON_RUFF_ARGUMENTS: "--select=E,F,W,I
--ignore=E501"` — that is `ruff check`, not `ruff format`. The `tests/` format drift (11 files)
is pre-existing and un-gated: the count is 11 both with and without my changes.

## THE BUG THAT ALMOST SANK THIS — `git grep -E` does not honour `\b`

Measured here, 2026-08-22, on the same file in the same second:

```
git grep -nE '\b(TaskCreate|TaskGet|TaskUpdate|TaskList|TodoWrite)\b' -- agents skills   -> 0 hits
git grep -nE   'TaskCreate|TaskGet|TaskUpdate|TaskList|TodoWrite'    -- agents skills   -> 4 hits
```

**An anchored pattern silently matches NOTHING and exits 0 — indistinguishable from a real
absence.** (The *mechanism* is untested — quoting, git's own regex engine, or `\b` read as a
backspace escape are all candidates. The actionable rule holds under every one of them, so do
not assert a mechanism you did not measure.)

It bit this task twice:

1. **Recon 1 reported "0 references to the todo tools."** False — there were 14. Only a later,
   differently-worded grep (`Task(Create|Update|List|Get) ` with no `\b`) exposed them. Had that
   second grep not been worded differently by accident, the entire live defect would have been
   missed and this task would have closed as "nothing to do".
2. **The unit 1-2 acceptance check passed while its condition was false** — it used the same
   `\b` pattern, so it greenlit a file that still said "using TaskList API" in its own TOC.

Both were caught, one by luck. **The `SendMessage`/`ListAgents` claim — which killed ~8 changelog
axes — used the SAME broken pattern and was re-run unanchored to be safe: it returns 1 hit, prose
in an archived TRDD, so that dismissal genuinely holds.**

**Rule: never use `\b` in `git grep`.** Use plain alternation and eyeball the hits, or use
`grep -rnE` where `\b` works. A grep that returns 0 is only evidence if the pattern is known to
be capable of matching.

## Evidence — units 1 and 2 (coordinator-verified, 2026-08-22)

| Check | Result |
|---|---|
| No live dead-tool instruction in `agents/` + `skills/` | **PASS** — only the 3 new "do not reach for" warnings remain |
| Stop hook `(a)` store untouched | **PASS** — `git diff --stat scripts/amia_stop_hook.py` empty |
| TOC lines match retitled §1.4.3 | **PASS** — agent L56 and procedure L11 both updated (L11 was missed on the first pass and caught by the corrected grep) |
| markdown lint **delta** | **ZERO new findings** under an ad-hoc `pymarkdown` invocation (my own `--disable-rules` list) — 18 before, 18 after, `diff` empty. Same tool both sides, so the DELTA is sound; this is **not** a claim that the markdown is clean, nor that it matches MegaLinter's own markdown gate |
| Whole-tree sweep (unanchored, archives excluded) | **PASS** — outside the 3 new warnings, the only hits are two hook-matcher allowlists (`claude-plugin-install.py:814-821`, `cpv_validation_common.py:199-208`). Correct to KEEP: the tools still exist in the 2.1.240 binary and `CLAUDE_CODE_ENABLE_TODO_TOOLS=1` restores them, so stripping them would manufacture false validation failures |
| Governance stamp is upstream drift (read the CODE, not the error string) | `check_governance_stamp_matches_live_spec` (L179-197) reads declared blob hashes from the persona and uses `gh` to fetch **live blobs from the upstream ai-maestro repo**. Confirms: ai-maestro governance drift, NOT Claude Code drift. Out of scope, on evidence |

## Found but NOT fixed — deliberate scope calls

1. **Stale hook-matcher allowlist** (`KNOWN_TOOL_MATCHERS`, `claude-plugin-install.py:796`).
   Missing every one of `SendMessage`, `ListAgents`, `Monitor`, `Artifact`, `ScheduleWakeup`,
   `ReportFindings`, `TaskOutput`, `CronCreate`, `DesignSync`, `RemoteTrigger`. **Warns, does not
   reject** (L899-910 appends to `warnings`), so a plugin matching on `SendMessage` gets a
   spurious "doesn't match any known tool". Cosmetic, and the staleness spans far more releases
   than 2.1.233-240 — fixing it means hand-entering a tool list, where a WRONG name is worse than
   a missing one (it would suppress a legitimate warning). Needs a decision, not a guess.
2. **`VALID_TOOLS` in `cpv_validation_common.py:183` is dead code** — defined, referenced nowhere.
3. **Stop-hook Check 3 inert** — nothing writes `.claude/tasks/`. Predates 2.1.233.
4. **Governance-stamp drift** — upstream ai-maestro; its own message says re-read and re-stamp,
   which is human judgment. **This is what makes `publish.py`'s G4 gate RED right now.**

## Evidence — units 5 and 6 (coordinator-verified, 2026-08-22)

| Check | Command | Result |
|---|---|---|
| Real CI lint gate | `ruff check --select=E,F,W,I --ignore=E501 scripts/claude-plugin-install.py tests/` | **All checks passed** |
| Types | `mypy` over all 4 changed files | **Success, no issues** |
| New tests | `pytest tests/test_uninstall_ownership_gate.py` | **4 passed** |
| Full suite | `pytest tests/` | **104 passed, 1 failed** |
| That 1 failure is pre-existing | stashed ALL changes, re-ran `test_governance_compliance.py` | **still 1 failed, 14 passed** — not ours |
| Non-vacuity (worker, shape confirmed) | gate deleted → tests 1-2 fail, 3-4 pass; restored → green | correct shape |
| jscpd duplication avoided | `grep -c spec_from_file_location` across the 3 test files | `_table_runner.py:1`, both test files `:0` |
| Post-stash integrity | gate comment + logic present | L2279 intact, 4 files changed |

**Separate pre-existing failure surfaced, NOT fixed (out of scope):**
`tests/test_governance_compliance.py::test_governance_stamp_matches_live_spec` — governance-stamp
drift. Predates this work; needs its own card.

## Evidence

### Unit 3 — verified by the coordinator, 2026-08-22

Ran `git grep -n -A1 'Claude Tasks'` over the five files. All 9 hits classified:

| File:line | Text | Class | Action |
|---|---|---|---|
| `kanban-as-truth.md:47` | "state is tracked in local **files** (Claude Tasks, markdown, JSON)" | (a) | none |
| `kanban-as-truth.md:119` | "Claude Tasks is for personal tasks, NOT project work" | concept | none |
| `agent-assignment-via-board.md:43` | "\| Claude Tasks **files** \| Not visible to other agents \|" | (a) | none |
| `projects-sync/README.md:27` | "Claude Tasks = Orchestrator personal tasks ONLY" | concept | none |
| `detailed-guide.md:18` | same sentence as above | concept | none |
| `detailed-guide.md:153` | TOC → §7.x integration list | TOC | retitle only if U1 retitles |
| `detailed-guide.md:173` | TOC → §1.8 | TOC | retitle only if U1 retitles |
| `examples-and-inline-troubleshooting.md:11,112,119` | E.7 troubleshooting section | concept | none |

### Unit 4 — worker report VERIFIED first-hand by the coordinator, 2026-08-22

Worker report: `20260822_194156+0200-installer-audit.md`. I re-read
`scripts/claude-plugin-install.py:2244-2309` myself rather than accept the claim.

| Item | Worker verdict | Coordinator | Evidence |
|---|---|---|---|
| `headersHelper` (2.1.238) | NO-CHANGE | **confirmed** | installer only writes its own `{"source":{"source":"directory",…}}` shape (L2160-2165); `_known_marketplaces()` does a bare `merged.update(entries)` (L758) — no key allowlist to reject an unknown key |
| `name@synced` (2.1.239) | NEEDS-FIX | **confirmed** | L2263/2271 `plug_dir.exists()` is not a gate (`else` only `warn()`s); L2291 `remaining==[]`; L2295+L2298 pop `extraKnownMarketplaces` and `enabledPlugins`; L2299 saves |
| `metadata.pluginRoot` (2.1.239) | NO-CHANGE | **confirmed** | 0 hits; only `do_doctor()` resolves string sources (L2805-2816) and only over marketplaces this installer itself created with `./plugins/<name>` sources |

**Root cause, and why the worker's proposed fix is rejected.** The worker recommended
special-casing `marketplace_name == "synced"`. That is a symptom patch. The actual defect is
that **`do_uninstall` mutates settings for a plugin it does not own** — a name blocklist
leaves the next foreign namespace equally broken. `do_enable`/`do_disable` (L2342-2401)
already refuse before touching settings; `do_uninstall` is the odd one out.

Gate on OWNERSHIP: refuse when `plugin_key not in INSTALLED_FILE["plugins"]` **and**
`not mp_dir.exists()`. A bare `plug_dir.exists()` check would be wrong — it would break the
deliberate half-removed-install cleanup path (dir already gone, settings entries left behind),
which is exactly why L2271 tolerates a missing dir today.

This is a **pre-existing defect that 2.1.239 made reachable** by creating a plugin-key
namespace Claude Code itself manages.

**Test-plumbing constraint (unit 6):** `_load_claude_plugin_install()` is private to
`tests/test_marketplace_source_types.py` (L47-64) and that is the only test loading the
installer. Copying those ~18 lines into a new test file would feed the **python-only** jscpd
CI gate (see `[[jscpd-ci-gate-scope-and-oracle]]`). Hoist the loader into the existing shared
`tests/_table_runner.py` instead — one source of truth, no duplication.

**Finding that reshapes units 1 and 2:** the "Claude Tasks" *concept* (a personal task list,
distinct from GitHub issues) survives intact — on Sonnet 5 / Opus 4.8+ it is served by the
on-disk `.claude/tasks/` convention the Stop hook already reads. Only the *mechanism*
(`TaskList` / `TaskCreate` / `TaskUpdate` / `TodoWrite`) is gone. So units 1-2 are a ~14-line
mechanism swap, **not** a concept purge. Unit 3 was largely ceremony; its two live TOC lines
fold into unit 1.
