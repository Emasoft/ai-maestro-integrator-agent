# TOC-embed fix spec (CPV validate_skill_comprehensive `validate_toc_embedding`)

Run ALL commands from plugin root:
`~/Code/EMASOFT-INTEGRATOR-AGENT/ai-maestro-integrator-agent`

## What the validator checks (authoritative — read scripts/cpv_validation_common.py:2119 `validate_toc_embedding`)

For every markdown link `[text](target.md)` in an owner file (SKILL.md or agent .md):
1. It resolves `target.md`. It reads the TARGET's own `## Table of Contents` section
   (regex `_TOC_SECTION_RE` = a heading line `## Table of Contents` / `## Contents` /
   `## TOC` / `## Index`, body until next `## ` or EOF). `extract_toc_headings()` returns
   the list-item entries of THAT section (each stripped of a leading `N.` numbering only).
2. It then takes the 50 lines AFTER the link line and checks, case-insensitively, whether
   EACH TOC entry string appears as a SUBSTRING somewhere in those 50 lines.
3. Result:
   - link is INSIDE a markdown list item (line matches `\s*(?:[-*+]|\d+\.)\s`):
     all entries present -> PASSED; some missing -> **WARNING** ("N/M TOC headings embedded").
   - link NOT in a list item: all present -> PASSED; some missing -> **MINOR**.
   All the in-scope findings are WARNING (the links are list items) — fixing them to 100%
   embedded makes them PASSED. (Task called them "MINOR/xref" loosely; oracle = this function.)

So the FIX = immediately after each list-entry link, embed (as nested sub-bullets, 2-space
indent — matching the existing style in these SKILL.md files) the EXACT strings returned by
`extract_toc_headings(target)` so every one is a substring of the following lines.

## Get the exact strings to embed (do NOT hand-transcribe headings from the body)

Use the helper — it prints, per owner file, per link, the EXACT bullet block to paste
(`  - <entry>` lines, the entry being precisely what the validator searches for, including
any embedded `[..](#anchor)` and the leading section number):

```bash
python3 scripts_dev/gen_toc_blocks.py
```

(That script is read-only. The intra-doc `(#anchor)` links it emits do NOT trip
`_MD_LINK_RE`, which only matches `.md` targets — safe to paste verbatim.)

## Budget guard (HARD — introduce NO new findings)

`scripts/validate_skill_comprehensive.py` `validate_token_budget`:
- > 500 lines  -> MAJOR (never breach)
- > 5000 chars -> MAJOR (never breach)
- > 4000 chars -> MINOR (do not newly cross this)

Agent files (agents/*.md) have NO size cap — embed the full TOC there.

For each SKILL.md, after replacing existing partial sub-bullets with the full TOCs, check
`wc -c SKILL.md`:
- If final size would EXCEED 5000 chars, OR would newly cross 4000 chars when the file is
  currently under 4000 -> you MUST TRIM the referenced file's TOC instead of embedding the
  full deep TOC. TRIM = edit the REFERENCED file's `## Table of Contents` section to MERGE
  granular sub-entries into fewer encompassing entries (drop the deepest `x.y.z`-style
  sub-bullets, keep the top-level section entries which are real `##`/`###` headings).
  NEVER delete reference body prose — only shrink the TOC list. Then re-run gen_toc_blocks.py
  (it reads the now-shorter TOC) and embed THAT shorter block.
- There is NO TOC-vs-heading consistency check and NO intra-skill anchor-link check, so
  trimming the TOC section is safe.

Record per owner file: EMBED-FULL or TRIM (and which refs trimmed).

## Editing rules
- Use the Read + Edit tools (transparent). Re-read before editing.
- Replace the EXISTING partial nested sub-bullets under each link (if any) with the full/
  trimmed block — do not leave stale partial bullets (they'd be duplicate noise, and the
  block must be the complete set).
- Keep the link line itself unchanged; put the sub-bullets on the lines immediately after.
- Do NOT touch frontmatter, the link targets, or any prose other than the TOC sub-bullets
  (in SKILL.md) and the `## Table of Contents` section (in a reference file, only if trimming).

## Verify (oracle)
Per owner file run the direct check and confirm ZERO WARNING/MINOR/NIT for its links:

```bash
python3 - <<'PY'
import sys; from pathlib import Path
sys.path.insert(0,"scripts")
from cpv_validation_common import validate_toc_embedding, ValidationReport
f=Path("<OWNER FILE PATH>"); base=Path("<BASE DIR>")   # base = the skill dir; for the agent file base = "."
rep=ValidationReport(); validate_toc_embedding(f.read_text(encoding="utf-8"), f, base, rep)
bad=[r for r in rep.results if r.level in ("WARNING","MINOR","NIT")]
print("REMAINING:", len(bad))
for r in bad: print(" ", r.level, r.message[:120])
PY
```

Then run the full skill validator and confirm no NEW findings and budget OK:

```bash
python3 scripts/validate_skill_comprehensive.py <SKILL DIR> --json 2>/dev/null \
 | python3 -c "import json,sys; d=json.load(sys.stdin); print('counts',d['counts']); \
[print(' ',r['level'],r['message'][:110]) for r in d['results'] if r['level'] in ('CRITICAL','MAJOR','MINOR')]"
```

A pre-existing `Description is long` MINOR and (on integration-protocols / ai-pr-review) a
pre-existing char-count MINOR are OUT OF SCOPE — do not fix them, but do NOT make them worse
(no new char-count MINOR/MAJOR). Make sure your block additions keep char count within the
limits above.
