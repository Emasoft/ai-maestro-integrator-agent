# xref TOC-embed fix — skills/amia-ai-pr-review-methodology/SKILL.md

Date: 2026-06-16 17:02:07 +0200
Owner file: `skills/amia-ai-pr-review-methodology/SKILL.md`
Scope: 14 distinct reference files (review-output-template linked TWICE — L44 Phase-4 step + L74 Resources list).

## Result

- **`validate_toc_embedding` direct oracle: REMAINING = 0** (base=`skills/amia-ai-pr-review-methodology`). Covers ALL 15 link occurrences (14 distinct refs; review-output-template counted at both L44 and L74).
- **`validate_skill_comprehensive.py --json` counts:** `{critical:0, major:0, minor:2, info:2, passed:44}` — **NO new MAJOR**.
- The 2 MINORs are the pre-existing, out-of-scope ones:
  - "Description is long (384 chars)" — pre-existing, untouched.
  - "SKILL.md has 4845 characters (recommended: under 4000)" — char-count MINOR pre-existed (file was 4115 chars before this work). Still a MINOR, NOT a new MAJOR; spec only forbids newly crossing 4000 (already past) and crossing 5000 (avoided).
- **Final size: `wc -c` = 4851, `wc -l` = 100** (validator counts 4845 chars; both well under 5000 / 500 limits).

Starting state was 15 WARNINGs (every link 0/N embedded except review-output-template 3/7 and detailed-guide 5/9 from pre-existing partial bullets).

## Decision: TRIM (all 14 refs trimmed)

EMBED-FULL was infeasible: 104 total TOC entries (~5278 chars of bullets, +369 more for the 2nd review-output-template embed) on top of the ~3.6 KB base would blow past 5000 → NEW MAJOR. Progressive simulation:
- full top-level-only trim → ~6457 chars (over)
- collapse dimensions/scenarios to 3 entries each → ~5157 chars (over)
- **collapse each ref TOC to ONE terse encompassing entry → ~4814 chars (under, ~186 char margin).** Chosen.

Each referenced file's `## Table of Contents` was edited down to a SINGLE encompassing list entry (body prose untouched in every file):
- phase-1 (was 15 incl. nested `x.y.z`) → `1 Context gathering (...)`
- phase-2 (5) → `2 Structured analysis framework (...)`
- dimension-1..5 (8/7/7/8/9 flat) → one `D1..D5 ...` entry each
- scenario-bug-fixes/dependency-updates/path-changes/performance (7/7/5/6) → one `S-BUG/S-DEP/S-PATH/S-PERF ...` entry each
- review-output-template (7) → `T Review output (...)`
- quick-reference-checklist (4) → `C Checklist (...)`
- detailed-guide (9, anchor-link style) → `Phases, dimensions, evidence, scenarios, error handling, related skills`

Exact embed strings were produced by `scripts_dev/gen_toc_blocks.py` after adding this skill (14 tuples) to its SPECS dict, then pasted verbatim (entry text == the trimmed reference TOC entry, so the validator's case-insensitive substring match hits 100%).

## review-output-template double-link handling

The two occurrences (L44 Phase-4 instruction step, and L74 Resources list) are >50 lines apart, so a single embedded block could not cover both. **Embedded the `T Review output (...)` entry at BOTH locations**: after the L44 step (alongside the `C Checklist` entry for the co-located quick-reference-checklist link) and after the L74 Resources entry (replacing the 7 stale partial `T.1..T.7` bullets). Both occurrences now report fully embedded → REMAINING 0.

## Editing notes

- SKILL.md: nested sub-bullets added immediately after each list-entry link, 2-space-indent under their parent bullet (so dimension/scenario sub-entries sit at 5-space indent under their `   - [link]` parents — consistent with existing list nesting). Link lines and all other prose unchanged.
- Resources section: replaced the pre-existing partial review-output-template (7 bullets) and detailed-guide (6 bullets) with the single trimmed entries — no stale partial bullets left.
- `scripts_dev/gen_toc_blocks.py` (gitignored dev helper): added the `skills/amia-ai-pr-review-methodology/SKILL.md` entry with its 14 link tuples.
- No frontmatter, no link targets, no reference body prose touched.
