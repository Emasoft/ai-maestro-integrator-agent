# Delegation plan — Phase 2 remediation (TRDD-BRRJK57P, USER-granted)

Units: 5

Gate: OPEN — 5 units total, 3 still to work. Units 1-2 are landed code awaiting one
shared AI review (running). K and L are parallel ONLY with file partitioning (both could
touch README): L owns `scripts/` exclusively and REPORTS doc mentions; all `.md`/workflow
edits belong to K (me). J is blocked-by L (deletion changes its site list).

| # | Unit | Files (mine) | Worker | Acceptance | Status |
|---|------|--------------|--------|------------|--------|
| 1 | TRDD-T3CLWN5Y handle strip + guard | (landed: 44650de) | prior session + me | AI review returns no CONFIRMED defect; card -> complete | verified |
| 2 | TRDD-ONCGHA1Q TDD gate un-inversion | (landed: b201375) | me | AI review returns no CONFIRMED defect; card -> complete | verified |
| 3 | TRDD-K3HJQG7U align stale docs | detailed-guide.md, README.md, .github/workflows/validate.yml, agents/…main-agent.md | me (coordinator-worker) | card's 5 acceptance greps green | verified |
| 4 | TRDD-LBAN7T2K remove dead vendored scripts | scripts/* (deletions ONLY; no .md) | worker-L | per-file reachability re-proved at deletion time; 3 hard-guard files untouched; suite+CPV green; doc-mention list reported | verified |
| 5 | TRDD-J097QZ54 fail-fast + unenforced claims | per-site (post-L tree) | TBD | card's 4 acceptance criteria | verified |

## Evidence

(appended as units verify)

### Evidence (2026-08-18 evening)

- Unit 1+2 VERIFIED and closed: AI review found 1 CRITICAL — and it was against MY fix,
  not the worker's. `gh pr view --json commits` is CHRONOLOGICAL (verified first-hand:
  react#37143, vscode#200000, committedDate ascends), so b201375 had inverted a
  behaviorally-correct gate. Reverted in ce4813c; behavior proven identical to the
  original on all 6 table cases by executing both versions. Guard widened to -b/-F body=
  aliases (review MINOR) in 887e518. Cards complete with honest Approval logs.
- Unit 3 (K) done by me: all 5 acceptance checks green — 0 create-issue-tasks refs,
  0 rules/ refs, 0 session-memory refs, README claim matches fresh 54-of-70 count
  (first re-count used a broken ugrep --include and returned an impossible 74/70;
  re-measured with find -exec grep), suite green. Commit 8bb018a.
- Unit 4 (L) verified: 24 deletions (worker said 23 — arithmetic slip inherited from the
  audit's own mislabeled count, every file individually re-proved dead), 4 guard files
  intact, publish.py still binds real cpv_network_resilience functions (executed),
  doc sweep clean. Commit e227e6e.
- Unit 5 (J) done by me post-L: site list shrank 16 -> 5, all 5 genuine best-effort
  probes narrowed with why-comments; AST sweep test added (14/14 suite); hooks.json
  evidence claim truth-fixed; 2 axis-2b claims judged no-change-needed (agent directive
  / persona behavior, not enforcement claims). Commit 83b21e0.
- All three new commits under one adversarial AI review now; cards at ai_review pending
  its verdict.

### Final (2026-08-18 23:40)

Units 3-5 VERIFIED: second ai_review run returned 0 defects with per-angle coverage
(first reviewer froze at report-writing — 297 KB transcript, 2-line stub, killed per
the movement taxonomy; the append-first re-brief finished in 117 s). Coordinator
spot-checks: validate.yml parses via yaml.safe_load; AST sweep test 2/2. All five
cards `complete` with Approval logs. Board: 5 complete, 1 todo (TRDD-62UP8NJS,
the v1-schema validator — NOT part of this delegation; next up).
