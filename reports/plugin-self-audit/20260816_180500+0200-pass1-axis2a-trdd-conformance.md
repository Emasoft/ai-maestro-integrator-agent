# Axis 2a — TRDD/kanban frontmatter conformance

Repo: `ai-maestro-integrator-agent`. Read-only audit, fix nothing.
Known/excluded: `scripts/amia_design_validate.py:57-59` stale v1 validator — TRDD-62UP8NJS, not re-reported here.

## Step 1 — target list (`find design -name '*.md' -type f | sort`)

1. design/archived/README.md — not a card (index doc)
2. design/archived/TRDD-20260620_043650+0200-8ddc5f37-maestro-persona-scen.md
3. design/archived/TRDD-20260622_023722+0200-2581d9ca-pin-cpv-v2136.md
4. design/archived/TRDD-20260807_194912+0200-8CKKY36P-align-cost-reporter-to-current-models.md
5. design/archived/TRDD-20260807_204323+0200-GJF8C8SR-pin-forked-skills-to-foreground.md
6. design/archived/TRDD-20260808_081250+0200-4KA9L26G-rebaseline-cpv-to-v530.md
7. design/archived/TRDD-20260808_105719+0200-1DG0HQ0H-add-resolver-tag-to-publish.md
8. design/archived/TRDD-20260808_111517+0200-RGXRISNX-guard-install-branch-rules.md
9. design/archived/TRDD-20260808_113113+0200-9MBKYW9E-verify-ci-after-release.md
10. design/archived/TRDD-20260808_114106+0200-K4WQ8ZTC-incorporate-r41-r52.md
11. design/archived/TRDD-20260808_123420+0200-2MD3YY57-async-approval-refresh.md
12. design/archived/TRDD-20260814_131651+0200-YSB9Y4AM-align-to-claude-code-2.1.232.md
13. design/archived/TRDD-dbf53e20-63e3-45d2-9223-c649d2b4cce8-claude-code-2.1.143-audit.md
14. design/proposals/README.md — not a card (index doc)
15. design/refused/README.md — not a card (index doc)
16. design/requirements/PRRD.md — not a TRDD (PRRD governance doc, exempt from this schema by definition)
17. design/tasks/TRDD-20260815_003747+0200-T3CLWN5Y-strip-placeholder-handles-from-postable-templates.md
18. design/tasks/TRDD-20260816_170012+0200-62UP8NJS-design-validator-still-on-v1-schema.md

14 actual TRDD cards (2, 3–13, 17, 18). 4 non-card files (1, 14, 15, 16) — verified absent of frontmatter-schema applicability by inspection of role (README/PRRD), not analyzed further.

## Step 2 — per-card verdicts (all frontmatter blocks read via `awk` between the two `---` markers)

| # | File (trdd-id) | Required fields present? | `column:` valid (17-list)? | dates ISO8601+offset? | title colon-free? | lists flow-style? | Verdict |
|---|---|---|---|---|---|---|---|
| 2 | 8ddc5f37 | yes (all 7) | `published` ✓ | ✓ | ✓ | ✓ (`labels:`, `test-requirements:`, `implementation-commits:`, `external-refs:` all `[...]`) | **OK** |
| 3 | 2581d9ca | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ | **OK** — minor: `superseded-by: 4KA9L26G` is a bare scalar, not flow-list `[4KA9L26G]`; not a required field, cosmetic only |
| 4 | 8CKKY36P | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ (`npt: []`, `eht: []`, `implementation-commits: [b626f20]`) | **OK** |
| 5 | GJF8C8SR | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ | **OK** |
| 6 | 4KA9L26G | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ | **OK** — minor: `supersedes: 2581d9ca` bare scalar, same cosmetic note as #3 |
| 7 | 1DG0HQ0H | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ (`external-refs: [integrator#22, integrator#23, ai-maestro TRDD-JT3U4ZVM]`) | **OK** |
| 8 | RGXRISNX | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ | **OK** |
| 9 | 9MBKYW9E | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ | **OK** |
| 10 | K4WQ8ZTC | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ | **OK** |
| 11 | 2MD3YY57 | yes (all 7) | `completed` ✓ | ✓ | ✓ | ✓ | **OK** |
| 12 | YSB9Y4AM | yes (all 7) | `completed` ✓ | ✓ | ✓ | n/a (no lists in this card's frontmatter) | **OK** |
| 13 | dbf53e20-63e3-45d2-9223-c649d2b4cce8 | yes (all 7) | `superseded` ✓ | ✓ | ✓ | ✓ (`superseded-by: [YSB9Y4AM]`) | **NONCONFORMING (id/filename format, not a required-field gap)**: `trdd-id` is a full UUIDv4 (`dbf53e20-63e3-45d2-9223-c649d2b4cce8`), not the v2 8-char uppercase base36 id, and the filename is `TRDD-<full-uuid>-<slug>.md` instead of `TRDD-<YYYYMMDD_HHMMSS±HHMM>-<id8>-<slug>.md` (no timestamp segment in the filename at all — `created:` inside the frontmatter is the only place the date lives). This is a v1-era card; TRDD v2 rules explicitly grandfather cards that predate the v2 id scheme, so this is flagged as a known-format deviation, not a schema violation requiring action. |
| 17 | T3CLWN5Y | yes (all 7) | `testing` ✓ | ✓ | ✓ | ✓ (`relevant-rules: []`, `implementation-commits: [44650de]`) | **OK** |
| 18 | 62UP8NJS | yes (all 7) | `todo` ✓ | ✓ | ✓ | n/a (no lists in this card's frontmatter) | **OK** |

## Summary

- **14 cards checked.**
- **0 nonconforming on required-field / column-enum / date-format / title / list-style grounds.**
- **1 card (dbf53e20, #13) carries a legacy v1-style UUID trdd-id and non-timestamped filename** — flagged as a known-format deviation (grandfathered per TRDD v2 migration rule), not a hard schema violation. No fix applied (read-only audit).
- **2 cosmetic bare-scalar-vs-flow-list notes** (`superseded-by:`/`supersedes:` as bare scalar instead of `[x]`) on cards #3 and #6 — cosmetic only, not required-field violations.
- 4 non-TRDD files in `design/**` (3 `README.md` index files + `PRRD.md`) were excluded from the frontmatter schema check by role; not analyzed further under this axis.

No edits made to any repo file. This is the complete report for Unit 2a.
