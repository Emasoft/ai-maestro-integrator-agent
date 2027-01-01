# Retire `amia-session-memory` skill (GitHub #12 / fleet-readiness step 3)

**When:** 2026-06-16 16:56:28 +0200
**Goal:** Migrate every reference from the obsolete `amia-session-memory`
skill to the new three-scope markdown-memory pair
`integrator-memory-recall` (recall/read) + `integrator-memory-write`
(write/update), then remove the old skill directory.

## Outcome

- **12 files migrated** (8 agents + README + 2 docs + 1 skill reference).
- **Grep clean:** YES — `grep -rIn "amia-session-memory" --include='*.md'
  README.md agents/ docs/ skills/` returns ZERO matches in tracked/in-scope
  `.md` source files.
- **Retired skill removed:** `git rm -r skills/amia-session-memory`
  (19 files; git-tracked → fully recoverable from history).
- **New skill dirs present:** `skills/integrator-memory-recall`,
  `skills/integrator-memory-write` (both pre-existed).

## Files changed

### Agents (frontmatter `auto_skills:` — replaced the one `amia-session-memory` entry with the two new entries, preserving YAML list style/indent; no duplicates introduced since none already listed the new skills)
1. `agents/amia-pr-evaluator.md`
2. `agents/amia-integration-verifier.md`
3. `agents/amia-committer.md`
4. `agents/amia-code-reviewer.md`
5. `agents/amia-bug-investigator.md`
6. `agents/amia-github-sync.md`
7. `agents/amia-screenshot-analyzer.md`
8. `agents/ai-maestro-integrator-agent-main-agent.md` (also already carried
   prose for both new skills at lines ~266-277 — left intact)

### README.md
- The table already had rows for `integrator-memory-recall` and
  `integrator-memory-write`, so per migration rule 2 the obsolete
  `amia-session-memory` row was simply REMOVED (no new rows added — would
  have duplicated).

### docs (prose / structures)
- `docs/AGENT_OPERATIONS.md` — updated the skills directory-tree listing
  (replaced `amia-session-memory/` leaf with the two new skill leaves) and
  the skills table (replaced the row with two new rows).
- `docs/FULL_PROJECT_WORKFLOW.md` — replaced the prose bullet with two new
  bullets describing recall and write.

### skill reference
- `skills/amia-integration-protocols/references/sub-agent-role-boundaries-template.md`
  — under the existing `## References` heading, replaced the
  `amia-session-memory/SKILL.md` link with two links
  (`integrator-memory-recall`, `integrator-memory-write`). **No markdown
  heading was added/removed/reworded** (the file's heading list is embedded
  as a TOC elsewhere and stays byte-identical) — only a `- [...]` list item
  changed.

## Verification

- **YAML frontmatter parse** (`python3 yaml.safe_load` on the frontmatter
  block) — all 8 edited agents returned **OK**; zero failures.
- **Task-spec grep** (`--include=*.md`) — the only residual matches are in
  `docs/AGENT_OPERATIONS.md.externbak` and
  `docs/FULL_PROJECT_WORKFLOW.md.externbak`. These are NOT in scope:
  - they are `.externbak` local backup artifacts, **not** `.md` source files
    (the `*.md` glob matches them only because the filename literally
    contains the substring `.md`);
  - they are **gitignored** (`git check-ignore` matched both) and untracked
    (`git ls-files` empty) — never part of the published repo;
  - they are NOT among the 13 `.md` files the task enumerated.
  Excluding the `.externbak` backups, the in-scope `.md` set is CLEAN.
  Per RULE 0 these untracked/gitignored backups were left untouched.

## Constraints honored

- Did NOT touch `agents/amia-api-coordinator.md` or any `SKILL.md`
  (another agent owns those).
- Did NOT edit `scripts/`, `hooks/`, or `plugin.json`.
- Did NOT run `git commit`/`push` or `publish.py`.
