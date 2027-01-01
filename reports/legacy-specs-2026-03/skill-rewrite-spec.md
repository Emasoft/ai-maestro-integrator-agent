# SKILL.md Rewrite Specification

## Goal

Rewrite SKILL.md to ≤4800 characters while maintaining usefulness as a compact index.

## CRITICAL RULES

1. Keep YAML frontmatter EXACTLY as-is (copy verbatim)
2. Total file size MUST be ≤4800 characters
3. **NEVER use markdown links to .md files** like `[text](references/file.md)` or `[text](file.md)` — these trigger validation checks
4. Reference files by plain text path in backticks: `references/file.md`
5. Keep this structure order: frontmatter → # Title → ## Overview → ## Prerequisites → ## Instructions → ## Output → ## Reference Documents → ## Examples
6. Move ALL removed content to a NEW reference file: `references/detailed-guide.md`

## Target Structure

```
---
(exact copy of existing frontmatter)
---

# (Same Title)

## Overview

(1-2 sentences summarizing what this skill does and when to use it)

## Prerequisites

(Brief bullet list, max 5 items)

## Instructions

1. (Step 1)
2. (Step 2)
...max 7 steps

### Checklist

- [ ] (Item 1)
...max 10 items

## Output

(Keep existing output table, compact)

> **Output discipline:** All scripts support `--output-file <path>`.

## Reference Documents

(Group reference files by category. Use plain text paths, NOT markdown links.)

**Category Name:**

- `references/file1.md` — one-line description
- `references/file2.md` — one-line description

**Another Category:**

- `references/file3.md` — one-line description

## Examples

### Example 1: (Title)

(One brief example, max 10 lines of code block)
```

## How to Decide What to Keep vs Move

- KEEP: Frontmatter, title, brief overview, prerequisites, instruction steps, output table, file listings
- MOVE to detailed-guide.md: Detailed explanations, long code examples, workflow descriptions, decision trees, error handling details, multiple examples
- The detailed-guide.md file MUST start with: `# (Skill Name) — Detailed Guide\n\n## Contents\n\n- [heading](#anchor)\n...`

## Character Budget Breakdown

- Frontmatter: ~300 chars
- Overview: ~200 chars
- Prerequisites: ~200 chars
- Instructions + Checklist: ~800 chars
- Output: ~300 chars
- Reference Documents: ~2000 chars
- Examples: ~500 chars
- Headings/spacing: ~200 chars
- TOTAL: ~4500 chars (with 300 char buffer)
