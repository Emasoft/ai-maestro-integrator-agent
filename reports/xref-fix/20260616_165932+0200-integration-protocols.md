# xref TOC-embed fix — amia-integration-protocols

**Owner file:** `skills/amia-integration-protocols/SKILL.md`
**Date:** 2026-06-16 16:59 +0200
**Result:** DONE — `validate_toc_embedding` REMAINING = 0; no new MAJOR; char count within budget.

## Scope

One owner file (`skills/amia-integration-protocols/SKILL.md`) and its 4 exclusively-owned links:

1. `references/ai-maestro-message-templates.md`
2. `references/sub-agent-role-boundaries-template.md`
3. `references/routing-checklist.md`
4. `references/phase-procedures.md`

(The `handoff-protocols` and `record-keeping` links in the same Resources list are NOT in scope and were left untouched.)

## Baseline

`validate_toc_embedding` reported 4 WARNINGs (one per in-scope link):

| Link | Baseline embedded |
|---|---|
| ai-maestro-message-templates.md | 5/17 |
| sub-agent-role-boundaries-template.md | 8/29 |
| routing-checklist.md | 5/23 |
| phase-procedures.md | 5/24 |

SKILL.md started at **4273 chars** (already > 4000 → pre-existing char-count MINOR, out of scope).

## Decision: TRIM (all 4 refs)

The 4 refs' full TOCs total **93 entries (~2800 chars)**. Embedding all would breach the 5000-char MAJOR limit. Per the spec, I TRIMMED each referenced file's `## Table of Contents` section to keep only the **top-level `##` section entries** and drop the 2-space-indented `###` sub-entries. No reference body prose was altered — only the TOC list was shrunk.

Trimmed TOC sizes (per re-run of `gen_toc_blocks.py`):

| Ref | TOC entries after trim | Sub-entries dropped |
|---|---|---|
| ai-maestro-message-templates.md | 5 (N.0 sections) | 12 (the N.x rows) |
| sub-agent-role-boundaries-template.md | 11 (`##` sections) | 18 (`###` rows) |
| routing-checklist.md | 5 (`##` sections) | 18 (`###` rows) |
| phase-procedures.md | 6 (`##` sections incl. Verification Summary) | 18 (`###` rows) |

Total embedded after trim = **27 entries** (5+11+5+6).

## Edits applied (transparent Read+Edit)

- **4 reference files:** removed the indented `  - ...` sub-entry lines from each `## Table of Contents`, keeping the top-level entries verbatim (anchors preserved).
- **SKILL.md Resources list:** replaced the existing partial sub-bullets under each of the 4 links with the exact `gen_toc_blocks.py` (post-trim) block. Specifically:
  - ai-maestro-message-templates: 5 entries (gen emits leading `0` numbering — embedded verbatim as the validator searches for those exact strings).
  - sub-agent-role-boundaries-template: expanded 7 → 11 entries (added Purpose, IRON RULES, Template Usage, References).
  - routing-checklist: 5 entries (already matched; now complete vs trimmed TOC).
  - phase-procedures: expanded 5 → 6 entries (added "Verification Summary").
  - Removed a stray blank line between the routing-checklist block and the record-keeping link to keep the markdown list contiguous.

Link lines, frontmatter, link targets, and all other prose unchanged.

## Verification (both passed)

1. **Direct `validate_toc_embedding`** (base=`skills/amia-integration-protocols`): **REMAINING: 0** (was 4).
2. **`validate_skill_comprehensive.py --json`:** counts `{critical: 0, major: 0, minor: 2, info: 2, passed: 39}`.
   - The 2 MINORs are both **pre-existing & out of scope**: "Description is long (344 chars)" and "SKILL.md has 4337 characters (> 4000)".
   - **No new MAJOR.** char_count = 4337 (validator) / `wc -c` = **4349 bytes** — well under the 5000 MAJOR threshold.

Net SKILL.md growth: 4273 → 4349 chars (+76). Pre-existing char-count MINOR remains (unchanged status), never crossed into MAJOR.
