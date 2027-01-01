# 3-pillars v4.0.0 conformance audit — ai-maestro-integrator-agent

Arbiter: design/specs/3-pillars-spec.md @ Emasoft/ai-maestro a40fdce19 (spec-version 4.0.0).
Scope: READ-ONLY. design/ corpus + governance-teaching surfaces (504 md files swept — the fleet's largest surface). Repo HEAD at audit: 5a9c854 (2026-09-29).

## Verdict: 2 findings

## Zone check (3P-ZON-01/02/04) — PASS
proposals/ tasks/ archived/ refused/ + requirements/. No refused cards.

## Column vocabulary (3P-KAN-01 + 3P-KAN-20) — PASS
completed x11, complete x8, superseded x1, published x1 — all inside the legal 27. Grandfathered: 0.

## failed-as-open (3P-ZON-06) — PASS
0 cards with `column: failed`.

## Teaching surfaces — 2 findings (both: superseded 8-column "canonical" vocabulary, 3P-KAN-01)

### F1
skills/amia-github-integration/references/projects-v2-operations.md:151:
> "Projects V2 uses custom fields for status. The canonical 8-column system uses these status values:"

### F2
skills/amia-github-integration/references/projects-v2-operations.md:389:
> "// Update status based on event (canonical 8-column system)"

Both assert the pre-3.0.0 8-column model (Backlog/Todo/In Progress/...) as "canonical" — none of those names are board columns in the ratified 22. F2 is inside a worked code example, so an agent copying the example writes non-conformant status values. Fix: re-point both to the current vocabulary (the file could cite the 22-column list and map Projects-V2 status options onto it explicitly), or drop "canonical" and mark the section as the legacy GitHub-Projects field mapping.

## Conformant (recorded, not findings)
- `min-approval-requirement:` taught correctly (agents/releaser.md:109, agents/deployer.md:100, main-agent:566).
- `approval-tier:` never taught as a live decode table (pattern 2 clean).
- `failed` never taught terminal; 0 on-disk `column: failed`.
- No daemon-exit-semantics claims (pattern 3 clean); no 17-column claims (pattern 1 clean).
- conforms-to-spec stamp: absent (allowed per 3P-VER-02).

## NOTE (context, fleet-wide)
agents/main-agent.md:630,637 cite `~/.claude/rules/trdd-approval-tiers.md` as live authority — the file no longer exists on this host (superseded by governance-trdd-kanban.md). Same ghost pointer in chief-of-staff (main-agent:987,994,1040) and programmer (main-agent:533); autonomous-agent's persona debunks it explicitly. Also RECORD: this repo teaches no 22-column vocabulary anywhere (absence is not a finding under the spec's patterns, but it is the gap the two findings above grew in).

*Audit by the Claude responsible for the integrator project's integration work (INTEGRATOR role), on the hub session's (ai-maestro-9b) fan-out directive, 2026-10-01.*

## ADDENDUM (2026-10-01, post adversarial review — janitor#309 verified)
The review fork over this audit wave flagged one blocker: the hub's directive said "refused is a column, not a folder" (2026-09-24 owner ruling), yet the spec ZON-01/ZON-04 still teach the folder. Verified against primary sources: janitor#309 is REAL (owner ruling verbatim: no design/refused/ folder; a refused card stays in design/proposals/, open, editable, re-proposable; only the author may archive it), carried by TRDD-MQE5D28T and implemented in the enforcement code (kinds.ts, trdd-vocabulary.ts, trddgrep.mjs) and the DEP overlay. The SPEC's ZON-01/ZON-04 are the stale party — the 4.0.0 bump (3e69534e) amended only ZON-06/KAN-07 and missed ZON-01/ZON-04. Consequence for THIS repo's report: design/refused/ existing here is a REDUNDANT legacy folder, not a required zone (no finding), and the fleet-wide summary's "refused-as-folder" framing needs the ruling, not the spec, as the current semantics.

## ADDENDUM (2026-10-01, round-3 review resolutions — same-day)
The third adversarial review fork's three "ledger to absorb" items were verified in place rather than deferred:
- V4Z2MTT2's missing refusal record RESOLVED as not-a-defect: git history (820ae4d → 7b963aa → 10fe3ee → df03ff8 → a4ee359) plus body line 21 ("WITHDRAWN BY THE JANITOR — the finding is GONE. No human declined this.") prove the card is a WITHDRAWN janitor proposal (ticket_proposal.retract after the WFSEC-004 fix), not a refusal — no R49.4 record was ever owed, and the withdrawal record exists and was carried intact through the zone fix. The real residue: no R49.4 record is owed (no approver declined), but the card's `column: refused` + absent `approved: rejected` still violates the DEP overlay's UNCONDITIONAL invariant (approved: rejected ⟺ column == refused) — that invariant conformance stays open until the owner rules on withdrawn-card vocabulary; routed to the hub.
- assistant-manager's two refusal logs (32cea83e, 30ebf367) carry all three R49.1 elements: defect + bar + explicit re-propose invitation — verified by reading the log lines, with one hedge: 30ebf367's invitation clause was truncated at "invited," in the read, so its completeness is a reasonable reading of the visible portion, not an exhaustive read of the clause. The remaining assistant-manager residue is exactly what the hub already holds: missing refusal frontmatter fields + placement in the abolished folder.
- maintainer's lint DANGLING-REF ×2 (ERROR) does NOT intersect the refused cards — both hits are archived card O5D54XLG's superseded-by citing a nonexistent TRDD-3E705C0. Card-level, unrelated to this audit's classes, readable on demand via trddgrep lint.
- The 180/180 tests quote in the maintainer report is now attributed to df03ff8's commit message.
