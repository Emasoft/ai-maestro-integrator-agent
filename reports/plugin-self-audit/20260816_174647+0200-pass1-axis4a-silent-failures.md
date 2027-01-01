# UNIT 4a — fail-fast violations / silent failures in scripts/*.py

Repo: ~/Code/EMASOFT-INTEGRATOR-AGENT/ai-maestro-integrator-agent
Scope: 44 files (checklist below). READ-ONLY audit, no fixes applied.

## Target checklist (44 files)

1. scripts/amia_design_create.py
2. scripts/amia_design_search.py
3. scripts/amia_design_validate.py
4. scripts/amia_download.py
5. scripts/amia_github_lifecycle_core.py
6. scripts/amia_github_lifecycle_issues.py
7. scripts/amia_github_lifecycle_projects.py
8. scripts/amia_github_lifecycle.py
9. scripts/amia_github_pr_gate_checks.py
10. scripts/amia_github_pr_gate.py
11. scripts/amia_github_report_formatters.py
12. scripts/amia_github_report.py
13. scripts/amia_pre_issue_close_hook.py
14. scripts/amia_pre_push_hook.py
15. scripts/amia_stop_hook.py
16. scripts/amia_sync_github_issues.py
17. scripts/amia_unicode_compliance.py
18. scripts/check_version_consistency.py
19. scripts/claude-plugin-install.py
20. scripts/cpv_network_resilience.py
21. scripts/cpv_token_cost.py
22. scripts/cpv_validation_common.py
23. scripts/gitignore_filter.py
24. scripts/lint_files.py
25. scripts/publish.py
26. scripts/setup_git_hooks.py
27. scripts/setup_marketplace_automation.py
28. scripts/smart_exec.py
29. scripts/update_marketplace_metadata.py
30. scripts/validate_agent.py
31. scripts/validate_command.py
32. scripts/validate_documentation.py
33. scripts/validate_encoding.py
34. scripts/validate_enterprise.py
35. scripts/validate_hook.py
36. scripts/validate_lsp.py
37. scripts/validate_marketplace_pipeline.py
38. scripts/validate_marketplace.py
39. scripts/validate_mcp.py
40. scripts/validate_rules.py
41. scripts/validate_security.py
42. scripts/validate_skill_comprehensive.py
43. scripts/validate_skill.py
44. scripts/validate_xref.py

## Findings (appended incrementally as found)

### Pattern sweep results (whole scripts/ dir, all 44 files)

- `except:` (bare) — **VERIFIED ABSENT**. `grep -n "^\s*except:\s*$" scripts/*.py` → 0 hits.
- `$?` (shell exit-status-after-pipe) — **VERIFIED ABSENT** in scripts/*.py (no shell snippets using it).
- `cmd | tee FILE | head` — **VERIFIED ABSENT**. Only hit is a comment in publish.py:1915 referencing "no exceptions" (not the pattern).

### `except Exception: pass` — swallowed exceptions (13 sites, 6 files)

#### 1. scripts/check_version_consistency.py:63-64 (also :91-92, :131-132, :167-168 — 4 sites, same shape)
```python
    try:
        with open(plugin_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        version = data.get("version")
        if version:
            return VersionLocation(file_path=plugin_json_path, version=str(version), source="version field")
    except Exception:
        pass
    return None
```
WHY silent: this is the tool's core "find the version in file X" probe, used 4x (plugin.json JSON parse L63, pyproject.toml regex L91, CHANGELOG.md regex L131, per-file `__version__` scan in a loop L167). A malformed/corrupt `plugin.json` (bad JSON), a permission error, or a bad encoding is caught by the same `except Exception` as "this file legitimately has no version field" and returns `None` either way. The whole point of `check_version_consistency.py` is to catch drift/inconsistency across version sources — a source silently dropped because its file is broken (not because it lacks a version) produces a false "consistent" verdict instead of surfacing the real defect (a corrupt plugin.json). Fail-fast would re-raise OSError/JSONDecodeError distinctly from "field absent", or at minimum print a warning before returning None.

#### 2. scripts/update_marketplace_metadata.py:166-167
```python
    if plugin_json_path.exists():
        try:
            with open(plugin_json_path, "r", encoding="utf-8") as f:
                plugin_metadata = json.load(f)
        except Exception:
            pass
    return {"name": plugin_name, "version": plugin_version, ...}
```
WHY silent: `plugin_metadata` stays `{}` on ANY failure (JSON syntax error, permission, encoding) with zero diagnostic. This function feeds marketplace.json metadata generation — a plugin whose plugin.json is corrupted silently ships with missing metadata fields instead of failing the metadata-update step.

#### 3. scripts/validate_marketplace_pipeline.py:597-598 — **validator swallowing the exact defect it's meant to catch**
```python
                if plugin_json_path.exists():
                    try:
                        with open(plugin_json_path, encoding="utf-8") as f:
                            plugin_data = json.load(f)
                        plugin_version = plugin_data.get("version", "")
                        if plugin_version and plugin_version != marketplace_version:
                            version_mismatches.append(...)
                    except Exception:
                        pass
                    break
```
WHY silent: this is inside `validate_marketplace_pipeline.py` — a validation gate whose job is to find version mismatches. If `plugin.json` is malformed JSON, the `except Exception: pass` eats the error, `break`s out of the loop, and the function proceeds as if that plugin had NO version mismatch — a validation gate that is fed a broken file and reports "no problem found" is the textbook fail-fast violation: the failure that should stop/flag the pipeline is converted into a false-pass.

#### 4. scripts/validate_xref.py:331-332 and :357-358 — same validator-swallows-defect pattern
```python
    if readme_path.exists():
        try:
            content = readme_path.read_text(errors="ignore")
            match = VERSION_PATTERN.search(content)
            if match:
                versions_found["README.md"] = match.group(1)
        except Exception:
            pass
```
and (pyproject.toml, L350-360):
```python
    if pyproject.exists():
        try:
            content = pyproject.read_text(encoding="utf-8")
            match = re.search(r'version\s*=\s*["\'](\d+\.\d+\.\d+)["\']', content)
            if match:
                versions_found["pyproject.toml"] = match.group(1)
        except Exception:
            pass
```
WHY silent: `validate_xref.py` cross-checks version numbers across README.md/marketplace.json/pyproject.toml to catch drift (`report.version_sources = versions_found`). If reading either file raises (encoding error, permission), the source is dropped from `versions_found` with no record — the cross-reference check then silently operates on a partial source set and can report "all versions consistent" when one source was actually just skipped due to an I/O error, not because it legitimately has no version string.

#### 5. scripts/cpv_validation_common.py:520-521, :531-532 — LOW RISK / acceptable
```python
    try:
        username = getpass.getuser().lower()
        ...
    except Exception:
        pass
    try:
        home = Path.home()
        ...
    except Exception:
        pass
```
WHY flagged but low-severity: these build a heuristic set of "usernames to redact from public output" (privacy-leak scanner). `getpass.getuser()`/`Path.home()` can legitimately raise in sandboxed/containerized environments with no real user — silently continuing without that heuristic username is a defensible degrade (best-effort privacy scan gets slightly weaker, not wrong). Still technically swallows the real exception type without logging; judgment call, not a hard violation.

#### 6. scripts/cpv_validation_common.py:690-691 — inside the gitignore-matching security-scan directory walk
```python
            for dirpath, dirnames, filenames in os.walk(root_path):
                rel_dir = Path(dirpath).relative_to(root_path)
                for name in dirnames + filenames:
                    rel_path = str(rel_dir / name) if str(rel_dir) != "." else name
                    if is_path_gitignored(rel_path, patterns):
                        ignored.add(rel_path)
        except Exception:
            pass
    return ignored
```
WHY silent: the `try` wraps the *entire* `os.walk` loop (not just one iteration) — confirmed by re-reading with wider context: the `except` sits at the same indent as a `try:` that starts before the `for dirpath...` loop. Any exception partway through the walk (e.g. a permission error on one subdirectory, a `relative_to` ValueError on a symlink escaping root) aborts the REST of the walk silently and returns whatever `ignored` set was built so far — a partial, silently-truncated ignore-list from a function used to decide what NOT to scan for security issues (i.e., false negatives in the opposite scan are plausible: files that should have been included in "ignored" set are dropped, or scanning based on stale ignore info). This is used by validation/security tooling, so a partial silent result has above-average consequence. **Not fully verified whether the outer function has a caller-side sanity check on `ignored`'s completeness — flagged for follow-up.**

#### 7. scripts/claude-plugin-install.py:78-79 — Windows console ANSI-mode setup — BENIGN, not a defect
```python
        kernel32 = ctypes.windll.kernel32
        ...
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass
```
WHY not flagged as a violation: cosmetic best-effort (enable ANSI colors on legacy Windows consoles); failure here has zero functional impact on the install itself. Consistent with fail-fast philosophy's own carve-out for genuinely optional behavior.

#### 8. scripts/claude-plugin-install.py:647-648 — best-effort informational-refs collector — LOW RISK
```python
    if bundled_mj.exists():
        try:
            mj = json.loads(bundled_mj.read_text(encoding="utf-8"))
            ...
            refs.append(...)
        except Exception:
            pass
    return refs
```
WHY flagged but low severity: `refs` is an informational list (used for a hint/diagnostic message elsewhere, not a control-flow gate) — a malformed bundled `marketplace.json` here silently produces fewer diagnostic hints rather than a false pass/fail; lower consequence than the validator sites above (#3, #4).

## Summary

- Files checked: 44 / 44 (full scope enumerated in checklist above).
- Findings: **13 instances of `except Exception: pass`** across 6 files, grouped above into 8 write-ups by shape/severity.
  - **High severity (validator swallows the exact defect class it exists to catch):** `validate_marketplace_pipeline.py:597-598`, `validate_xref.py:331-332`, `validate_xref.py:357-358` — 3 sites.
  - **Medium severity (silent metadata/version-source drop, non-validator context):** `check_version_consistency.py` ×4 (L63-64, L91-92, L131-132, L167-168), `update_marketplace_metadata.py:166-167` — 5 sites.
  - **Medium severity (security-relevant directory walk truncated silently):** `cpv_validation_common.py:690-691` — 1 site, flagged for follow-up on caller-side completeness assumptions.
  - **Low/benign (cosmetic or informational-only, no control-flow consequence):** `cpv_validation_common.py:520-521`, `cpv_validation_common.py:531-532`, `claude-plugin-install.py:78-79`, `claude-plugin-install.py:647-648` — 4 sites.
- `except:` bare, `$?`-after-pipe, and `tee|head`-truncation patterns: **verified absent** repo-wide.
- Not exhaustively checked within the tool-call budget (report as "not verified", not "verified absent"):
  - Whether every `subprocess.run(...)` call's `result.returncode` is actually branched on by its caller (many call sites found; spot-checked `amia_sync_github_issues.py` labels-update path — looks correct, converts to explicit bool). A full per-call audit of all ~25 `subprocess.run` sites was out of budget.
  - Whether any file/subprocess handle is opened without `try/finally` — not swept; most call sites use `with open(...)` (context-manager-safe) based on spot checks above, but not exhaustively verified for every one of the 44 files.
