# Delegation plan

Fleet mandate TRDD-BRRJK57P Phase 1 — self-audit of `ai-maestro-integrator-agent`
across four axes. **Discovery only; no unit may modify the repo.**

Gate: **OPEN — 4 units** (≥3 threshold). Units are the four mandate axes. They are
independent: no axis needs another axis's in-progress state. Each unit is a two-stage
chain (pass 1 DISCOVER → pass 2 FALSIFY) because the mandate requires the second pass
to try to REFUTE the first; the stages are serial *within* a unit, parallel *across*
units.

File ownership: every worker is READ-ONLY on the repo and WRITES ONLY its own report
under `reports/plugin-self-audit/`. No two workers write the same file, so the
non-overlap rule holds trivially.

Units: 4

| # | Unit | Files (mine) | Worker | Acceptance | Status |
|---|------|--------------|--------|------------|--------|
| 1 | Axis 1 — missing features (docs promise vs shipped tree) | `…-pass1-axis1-missing-features.md`, `…-pass2-axis1-falsify.md` | worker-a1p1, worker-a1p2 | Both reports exist; every candidate carries file:line + exact command; each has verdict CONFIRMED/REFUTED; ≥1 cited line re-verified by me | verified |
| 2a | Axis 2 — TRDD/kanban frontmatter conformance across `design/**` | `…-pass1-axis2a-trdd-conformance.md` | worker-a2a | Enumerates the card list FIRST, then checks each; report exists with per-card verdict | verified |
| 2b | Axis 2 — claimed-vs-enforced: each "enforced by X" claim read against X | `…-pass1-axis2b-claims.md` | worker-a2b | Enumerates the claims FIRST; each row cites claim file:line AND guard file:line | verified |
| 3 | Axis 3 — scripts alignment (installed vs repo, real flags, loud failure, wiring) | `…-pass1-axis3-scripts.md`, `…-pass2-axis3-falsify.md` | worker-a3p1, worker-a3p2 | Same shape as unit 1; reachability tested through the import graph, not filename greps | verified |
| 4a | Axis 4 — fail-fast violations / silent failures in `scripts/*.py` | `…-pass1-axis4a-silent-failures.md` | worker-a4a | Enumerates the 44 script files FIRST, then checks each; report exists | verified |
| 4b | Axis 4 — conflicts with other installed plugins (command/skill/settings-key collisions) | `…-pass1-axis4b-conflicts.md` | worker-a4b | Enumerates this plugin's own names FIRST, then checks each against the installed set | verified |

## Re-scoping note (units 2 and 4)

The first attempt at units 2 and 4 was killed by me at 39 minutes with nothing on
disk. **My call was half-right and the diagnosis was wrong, which is worth recording
because the fix follows from the real cause.** They were NOT stalled: their final
states showed genuine progress (axis 2 had located
`scripts/amia_design_validate.py:59 REQUIRED_FIELDS = {"type","status"}`; axis 4 was
into subprocess/resource-leak checks). They were slow and — the actual defect — they
**wrote nothing until the very end**, so 39 minutes of real findings existed only
inside a context I then destroyed.

The siblings that succeeded did not succeed by being faster; they happened to write
their report at minute 1. So the brief, not the worker, was at fault twice over:

1. **Unbounded scope.** "Audit governance" / "find bugs" has no enumerable target and
   therefore no natural stopping point. The successful axes had one (`commands/`,
   `scripts/*.py`). Fix: every re-scoped unit must ENUMERATE ITS TARGET LIST FIRST and
   report against that fixed list.
2. **No incremental durability.** A worker that writes only at the end has an
   all-or-nothing deliverable. Fix: append each candidate to the report AS IT IS
   FOUND, so a kill costs one candidate, not the whole pass.

**Evidenced after the fact (2026-08-16 ~20:00), and it confirms the kill was a real
loss rather than a lucky escape.** A peer session reported a fleet-wide pattern of
FROZEN workers — zero writes, transcript mtime flat for 2h45m — where killing costs
nothing. That is NOT what happened here. Transcript sizes:

| worker | transcript | outcome |
|---|---|---|
| axis2 (killed) | **266 KB** | no report |
| axis4 (killed) | **201 KB** | no report |
| axis2a (succeeded, 58 s) | 73 KB | full report |
| axis4a (succeeded, ~2 min) | 158 KB | full report |

The two that produced nothing had accumulated MORE activity than either that produced
a full report. A frozen worker cannot write 266 KB. So there are two failure modes
behind one outward signature (quiet + no artifact): **frozen** (killing is free) and
**live-but-silent** (killing destroys findings). Mine were the second.

Method caveat worth carrying: transcript mtime discriminates the two, but ONLY on a
live worker. Post-kill it is useless — the kill stamps mtime to kill time, so both
modes look identical afterwards. Here only SIZE could separate them. Poll mtime
before deciding, never as a post-mortem.

Salvaged from the wreck: axis 2's finding was real and I verified it myself —
`scripts/amia_design_validate.py:57-59` carries THREE independent v1 assumptions
(required fields, status vocabulary, id pattern), now recorded in TRDD-62UP8NJS.

**The re-scope worked, measurably:** unit 2a returned in 58 s / 4 tool calls where the
unbounded version ran 39 min and produced nothing, and unit 4a had 54 lines on disk at
the one-minute mark where the old brief had zero.

### Unit 2a (TRDD conformance) — VERIFIED, and the zero is a REAL zero

`0 nonconforming` is the shape my own brief warns about — a checker that finds nothing
is indistinguishable from one that never checked. So I re-derived it independently and
attached a positive control:

```
cards: 14 nonconforming: 0
POSITIVE CONTROL (a card that SHOULD fail):
  missing detected: True | bad column detected: True
```

My FIRST attempt disagreed with the worker (18 files, 4 "nonconforming"). The worker was
right and I was wrong: my `rglob('*.md')` swept in three `README.md` files and `PRRD.md`,
none of which are cards. Scoped to `TRDD-*.md` the counts match exactly at 14/0.

Worth keeping, because it is the same class of error as the axis-3 needle mismatch one
level up: **a disagreement between checker and re-check is not evidence the checker is
wrong — it is evidence the two instruments have different scopes, and the wrong one may
be mine.** Resolve by comparing the target SETS before comparing the verdicts.

### Unit 4a (silent failures) — VERIFIED, plus 3 additional findings I contributed

Re-derived with an AST walk (not grep — a multi-line `except:` body is invisible to a
line-oriented needle). My raw count was 45 swallowing handlers vs the worker's 13, which
again turned out to be scope, not conflict:

| class | count | verdict |
|---|---|---|
| `except Exception: pass` | **13 in 6 files** | the finding — matches the worker EXACTLY |
| `except (json.JSONDecodeError, Exception): pass` | 3 | **MISSED by the worker — my addition** |
| narrow (`ValueError`, `OSError`, `JSONDecodeError`, …) | 29 | correctly excluded; targeted catches are fail-fast-compatible |

Its negative claims also hold: TRUE bare `except:` = 0, `tee … | head` = 0 (verified by
me, AST and grep respectively).

### Unit 2b (claimed vs enforced) — VERIFIED. **The audit's headline finding.**

11 claims checked, 4 NOT ENFORCED. Three are documentation/persona gaps (evidence
"required" that is only recommended; `required_linear_history` and a coverage
threshold that are prose-only with no mechanical gate). The fourth is a functional
bug in a safety gate, and I proved it by EXECUTING the shipped function rather than
reading it — a claim that a comparison is "backwards" is itself easy to get backwards:

```
$ uv run python -c "… from amia_pre_issue_close_hook import verify_tdd_sequence …"
CORRECT RED->GREEN     -> is_valid=False  "GREEN commit appears BEFORE RED commit in history"
WRONG GREEN->RED       -> is_valid=True
```

`amia_pre_issue_close_hook.py:283` rejects correct TDD histories and admits incorrect
ones. Lines 276-279 state the newest-first rule CORRECTLY and line 283 then treats
that exact condition as the failure. Filed as **TRDD-ONCGHA1Q** (severity high),
commit 50b044f.

The general lesson, which is why this axis was worth running at all: **a guard whose
mechanism is present and wired can still measure the wrong thing.** Everything
structural looked healthy — function exists, `main()` calls it, exit 2 blocks. Only
running it on one known-good and one known-bad input exposed it. Two inputs. That is
what an enforcement claim costs to check, and it is why "cite the guard" is not the
same as "check the guard".

### Unit 4b (plugin conflicts) — VERIFIED, and its zero is trustworthy

33 names, 0 collisions. A near-zero was the EXPECTED result here (nearly every name is
`amia-*` prefixed), which is exactly when a false zero hides best — so the brief
required a positive control and I re-ran it myself:

```
$ find ~/.claude/plugins/cache -maxdepth 5 -type d -name 'verification-before-completion' | wc -l
3          # duplicates ARE detectable by this method
$ (20 of our skill names checked against every other cached plugin)
           # no COLLISION lines
```

The control finding a genuine 3-way duplicate is what makes our 0 evidence of absence
rather than evidence of a broken search.

**The 3 it missed are the worst shape of the defect**, all in `validate_xref.py:319,346,530`:
`except (json.JSONDecodeError, Exception)` READS as a targeted catch but `Exception`
subsumes the whole tuple, so it swallows everything while looking disciplined. A reviewer
scanning for `except Exception` — which is what the worker searched for — slides straight
past it. Lower priority only because `validate_xref.py` is in the 13 confirmed-dead files
(unit 3), but it becomes live the moment that file is revived, and the pattern is worth
grepping for fleet-wide.

Coordinator (me): I do not perform a unit's audit. I verify each unit's cited lines
myself before any candidate becomes a finding — required both by the mandate's own
acceptance criteria and by the standing rule that a subagent report is a hypothesis,
never a fact.

## Evidence

Recorded as each unit is verified. Commands are what I ran myself, not what a worker
reported running.

### Unit 3 (axis 3) — pass 1 reviewed, ONE CANDIDATE REFUTED BY ME

The pass-1 report listed `cpv_validation_common.py` among 16 "dead, never-invoked"
files. **Refuted.** `scripts/validate_marketplace.py` — which the same report concedes
IS wired, via `tests/test_marketplace_source_types.py:41` — imports it at lines 32, 39,
42 and 1428.

```
$ uv run python -c "import sys; sys.path.insert(0,'tests'); sys.path.insert(0,'scripts')
  import validate_marketplace as vm
  print('loaded:', 'cpv_validation_common' in sys.modules)"
loaded: True
module file: .../scripts/cpv_validation_common.py
```

Root cause: the sweep's needle was `filename.py`, which can only see DIRECT references.
Reachability runs through the IMPORT GRAPH. Acting on the finding as written would have
deleted a module the passing suite loads. Pass 2 carries this as its model test.

Positive control confirming the sweep was not systematically zeroed: `publish.py` → 78
external references by my own count.

**Pass 2 result: 20 confirmed, 3 refuted.** My single refutation generalized — the same
needle mismatch produced two more false positives, both verified by me:

`cpv_network_resilience.py` — pass 1 called it dead weight. `scripts/publish.py:75`
imports it, and the binding is real, not the fallback shim:

```
$ uv run python -c "import sys; sys.path.insert(0,'scripts'); import publish
  print(publish.gh_with_retry.__module__)"
cpv_network_resilience
```

This one is the dangerous shape: the import sits under `except ImportError` with no-op
shims, so deleting the file would NOT fail the build — publish.py would keep running and
silently lose retry on every `gh`/`git` network call, announcing it only on stderr.

`gitignore_filter.py` — pass 1 called it "orphaned… dead in isolation" and explicitly
claimed to have checked that no C1 file imports it. That claim was false; five real
importers exist, three of them in confirmed-live modules:

```
$ grep -rn 'from gitignore_filter import' --include='*.py' scripts/
lint_files.py:33 · cpv_validation_common.py:807,1846,2011 · validate_marketplace.py:1436
$ uv run python -c "… m.get_gitignore_filter(Path('.')) …"
returned: gitignore_filter.GitignoreFilter     # a working instance, not a stub
```

**Root cause of all three false positives is one instrument error:** pass 1's needle was
`filename.py`, but a Python import never spells the extension. The sweep could only ever
see direct, extension-bearing references, so it was blind BY CONSTRUCTION to the entire
import graph — and its zeros looked like evidence of death. Its positive control
(`publish.py` → 23 refs) did not catch this, because `publish.py` IS referenced with its
extension elsewhere; a control only proves the needle it shares.

13 of 14 vendored `validate_*.py` files remain CONFIRMED dead after the same
bare-name/subprocess/runpy/entry-point re-search. **Unit 3 VERIFIED.**

### Unit 1 (axis 1) — pass 1 reviewed, 3 of 4 candidates verified by me

```
$ find commands -type f | wc -l
0                                   # C1 confirmed — commands/ is empty
$ grep -n 'create-issue-tasks' skills/amia-kanban-orchestration/references/detailed-guide.md
45:## Command Integration: /create-issue-tasks    # documented with usage syntax

$ find . -maxdepth 1 -name rules -type d | wc -l
0                                   # C2 confirmed — no rules/ dir
$ grep -n 'rules/\*\*' .github/workflows/validate.yml
13:      - 'rules/**'               # …yet CI still triggers on it

$ find skills -name '*.py' -path '*/scripts/*' | wc -l
70
$ grep -l -- '--output-file' $(cat /tmp/ss.txt) | wc -l
54                                  # C4 confirmed — README's "All 60+" is false
```

C3 verified by me after pass 2 returned it CONFIRMED:

```
$ sed -n '296,300p' agents/ai-maestro-integrator-agent-main-agent.md
… (Distinct from `amia-session-memory`, which restores
transcript/session context — a different concern, and an allowed per-plugin skill.)
$ find skills -maxdepth 1 -iname '*memory*' | wc -l
0                                   # no memory skill ships
$ git show 61124e6 --stat | grep -c 'main-agent.md'
0                                   # the retirement commit never touched this file
$ git log -1 --format='%h %s' 61124e6
61124e6 feat(memory): retire per-plugin integrator-memory; R24 global directive…
```

So the main agent's own prompt tells it a deleted skill is "an allowed per-plugin
skill" that "restores transcript/session context". Two retirements (2026-06-16 and
2026-06-19) each updated the frontmatter and left the body prose — the dangling
pointer outlived both. **Unit 1 VERIFIED: 4 confirmed, 0 refuted.**

Count note: pass 1 said 14 scripts lack the flag, pass 2 said 16; my own count
(70 total − 54 with flag) gives 16. The discrepancy is file-list construction
(`grep -L` over a saved list vs `grep -rl` over the glob), not the underlying fact.
Either number falsifies "All".

Additionally: pass 1 marked `README.md:160`'s "0 CRITICAL / 0 MAJOR / 0 MINOR / 0 NIT"
as NOT VERIFIED. I ran the validator myself today —
`uvx --from git+…/claude-plugins-validation@v5.3.0 cpv-remote-validate plugin . --strict`
returned `CRITICAL=0 MAJOR=0 MINOR=0 NIT=0`. The claim is **true**, so it is NOT a
finding. Recorded because "not verified" and "verified false" must never collapse.
