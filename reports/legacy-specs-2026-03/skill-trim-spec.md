# SKILL.md Trim Specification

## Goal
Trim SKILL.md to ≤3950 characters (50-char buffer under 4000 limit).

## CRITICAL RULES

1. Keep YAML frontmatter EXACTLY as-is (copy verbatim)
2. Total file size MUST be ≤3950 characters
3. **NEVER use markdown links to .md files** — use backtick paths only
4. Keep this structure order: frontmatter → # Title → ## Overview → ## Prerequisites → ## Instructions (with ### Checklist) → ## Output → ## Reference Documents → ## Error Handling → ## Examples → ## Resources
5. Move ALL removed content to the EXISTING `references/detailed-guide.md` — APPEND to it, do NOT overwrite
6. The "Copy this checklist and track your progress" phrase MUST remain before the checklist
7. The `> **Output discipline:** All scripts support --output-file <path>.` line MUST remain after the Output table

## Trimming Strategies (in order of preference)

1. **Compress Reference Documents** — Replace individual file listings with: `See \`references/\` directory for all reference documents.`
2. **Shorten Overview** — 1 sentence max
3. **Reduce Prerequisites** — 3 items max
4. **Compress Instructions** — 5 steps max, shorter text per step
5. **Reduce Checklist** — 7 items max
6. **Shorten Error Handling** — 1 sentence
7. **Shorten Resources** — 1 line

## Example Fix (for files needing input/output examples)

If the file is one of: amia-ai-pr-review-methodology, amia-code-review-patterns, amia-quality-gates, amia-tdd-enforcement

Then ensure the Examples section contains a code block (``` markers). Example:

```
## Examples

### Patch Release

```bash
python scripts/amia_release_verify.py --repo owner/repo --version 1.2.4
# Output: {"status": "ready", "blocking_issues": 0}
```
```

The word "Output:" followed by content satisfies the validator.

## Character Budget

- Frontmatter: ~300 chars
- Overview: ~100 chars
- Prerequisites: ~150 chars
- Instructions + Checklist: ~700 chars
- Output table: ~250 chars
- Reference Documents: ~800 chars (or ~100 if using "See references/")
- Error Handling: ~150 chars
- Examples: ~300 chars (must include code block)
- Resources: ~100 chars
- Headings/spacing: ~200 chars
- TOTAL: ~3250 (with ~700 char buffer)
