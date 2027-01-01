#!/usr/bin/env python3
"""Real tests for the post-release CI verification stage (CPV v5.1.1's gap).

No mocks for the network: these poll the real GitHub check-runs API for real
commits in this repo. Substituting that read would test a different function than
the one that ships, and the stage exists precisely because a *green publish* is
not evidence of a *green build*.

## The hole being closed

`baseline-pr-and-checks` grants an admin bypass so `publish.py` can push straight
to the default branch — so the required status checks **never gate the release
push**. Without this stage the pipeline prints "Published successfully" purely
because `git push` and `gh release create` returned 0, having verified nothing
about whether the released commit builds. A red CI on a published tag would sit
unnoticed until somebody happened to look.

## Fail-closed is the property under test

An unreadable check-run list must never yield a green verdict. This was a real bug
caught while writing this: the first implementation returned `0` ("check manually")
when the API could not be read, which reports success on no evidence — the exact
inversion the branch-rules guard was written to avoid two commits earlier.

Two INDEPENDENT mechanisms enforce that, which the falsification made visible: the
`runs is None` branch keeps polling and exits 1 at the deadline, AND the green branch
requires at least one live check, so even a bare `[]` cannot report green. Injecting
`[] on failure` — the dangerous shape — therefore leaves these checks passing. That is
defence in depth, not a decorative test: injecting a read that WRONGLY reports success
(the only shape that reaches a false green) does make `check_unreadable_fails_closed`
fail. `check_unreadable_read_returns_none` pins the `None`-vs-`[]` contract at the
function level so a future refactor cannot quietly remove one of the two mechanisms.

Runs two ways:

  uv run --with pytest pytest tests/test_ci_verification.py -q
  uv run python tests/test_ci_verification.py

Standalone exit: 0 all pass (or honestly skipped), 1 any failure.
"""

from __future__ import annotations

import io
import shutil
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))
sys.path.insert(0, str(PLUGIN_ROOT / "tests"))

import publish  # noqa: E402  # pyright: ignore[reportMissingImports]
from _table_runner import (
    run_table,  # noqa: E402  # pyright: ignore[reportMissingImports]
)

# The v1.3.9 release commit: pushed, CI completed, known green.
GREEN_SHA = "8c16c2882bba8774d508a0b397a16954ed915688"
UNKNOWN_SHA = "0" * 40


def _gh_usable() -> bool:
    if not shutil.which("gh"):
        return False
    r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True, check=False)
    return r.returncode == 0


SKIP_REASON = "gh CLI missing or unauthenticated — cannot read the LIVE check-runs API"


def _run_stage(sha: str, *, timeout: int = 6, poll: int = 2) -> tuple[int, str]:
    """Run the real stage against `sha`, with the deadline shortened for tests."""
    old_t, old_p = publish.CI_VERIFY_TIMEOUT_SEC, publish.CI_VERIFY_POLL_SEC
    old_git = publish._git_stdout
    publish.CI_VERIFY_TIMEOUT_SEC, publish.CI_VERIFY_POLL_SEC = timeout, poll
    # Only HEAD resolution is redirected — the check-runs read stays live, which
    # is the part whose behaviour is under test.
    publish._git_stdout = lambda root, cmd: sha if "rev-parse" in cmd else old_git(root, cmd)
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            rc = publish.stage_verify_ci(PLUGIN_ROOT, "0.0.0", dry_run=False)
    finally:
        publish.CI_VERIFY_TIMEOUT_SEC, publish.CI_VERIFY_POLL_SEC = old_t, old_p
        publish._git_stdout = old_git
    return rc, buf.getvalue()


# ── The checks ──


def check_push_only_jobs_are_not_gates() -> str:
    """Push-only jobs are excluded — they never run on a PR and must not be awaited."""
    if not {"notify", "release"} <= publish.CI_VERIFY_IGNORE:
        return f"FAIL: ignore-set is {publish.CI_VERIFY_IGNORE!r}"
    return "PASS"


def check_green_commit_verifies() -> str:
    """A real released commit with green CI verifies successfully."""
    if not _gh_usable():
        return f"SKIP: {SKIP_REASON}"
    rc, out = _run_stage(GREEN_SHA)
    if rc != 0:
        return f"FAIL: green commit returned {rc}: {out.strip()[:180]}"
    if "CI green" not in out:
        return f"FAIL: no green confirmation: {out.strip()[:180]}"
    return "PASS"


def check_unreadable_fails_closed() -> str:
    """An unreadable check-run list exits NON-ZERO — never a green verdict on no evidence."""
    if not _gh_usable():
        return f"SKIP: {SKIP_REASON}"
    rc, out = _run_stage(UNKNOWN_SHA)
    if rc == 0:
        return f"FAIL: unreadable list reported success: {out.strip()[:180]}"
    if "NOT verified" not in out:
        return f"FAIL: exited non-zero but did not say it was unverified: {out.strip()[:180]}"
    return "PASS"


def check_unreadable_read_returns_none() -> str:
    """An unreadable check-run list yields None — never [] read as 'nothing failed'."""
    # Pins the contract at the function level, independently of the stage's own
    # second guard (no live check means "waiting"). Both must survive a refactor.
    if not _gh_usable():
        return f"SKIP: {SKIP_REASON}"
    got = publish._ci_check_runs("Emasoft/this-repo-does-not-exist-amia-ci-test", UNKNOWN_SHA)
    if got is None:
        return "PASS"
    return f"FAIL: unreadable list returned {got!r} instead of None"


def check_dry_run_does_not_poll() -> str:
    """Dry-run reports intent and returns 0 without touching the network."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = publish.stage_verify_ci(PLUGIN_ROOT, "0.0.0", dry_run=True)
    if rc != 0:
        return f"FAIL: dry-run returned {rc}"
    if "Would wait" not in buf.getvalue():
        return f"FAIL: dry-run said nothing: {buf.getvalue().strip()[:120]}"
    return "PASS"


# The v1.9.0 release commit: a superseded CI run left `Test=failure` in a cancelled
# suite while the live run was green, and the old poller called the release red.
SUPERSEDED_SHA = "65faafb3f75c56483d0d05f28e996a29c096e011"

LIVE, OLD, QUEUED = 1, 2, 3
SUITES = {
    LIVE: {"id": LIVE, "status": "completed", "conclusion": "success"},
    OLD: {"id": OLD, "status": "completed", "conclusion": "cancelled"},
    # Third-party apps leave suites like this one queued forever, with no check-run.
    QUEUED: {"id": QUEUED, "status": "queued", "conclusion": None},
}


def _check_run(name: str, conclusion: str | None, suite: int = LIVE, status: str = "completed") -> dict:
    return {"name": name, "status": status, "conclusion": conclusion, "suite": suite}


def check_superseded_release_is_green() -> str:
    """The real v1.9.0 commit verifies green despite its cancelled duplicate run."""
    if not _gh_usable():
        return f"SKIP: {SKIP_REASON}"
    rc, out = _run_stage(SUPERSEDED_SHA)
    if rc != 0 or "CI green" not in out:
        return f"FAIL: returned {rc}: {out.strip()[:180]}"
    return "PASS"


def check_verdicts() -> str:
    """Each combination of check-run and owning suite gets the right verdict."""
    running = {**SUITES, LIVE: {"id": LIVE, "status": "in_progress", "conclusion": None}}
    ok = _check_run("Test", "success")
    cases = {
        "leftover failure in a cancelled suite": ([ok, _check_run("Test", "failure", OLD)], SUITES, "green"),
        "failure in the live suite": ([_check_run("Test", "failure")], SUITES, "failed"),
        "live failure beside a cancelled success": (
            [_check_run("Test", "failure"), _check_run("Test", "success", OLD)], SUITES, "failed"),
        "timed out": ([_check_run("Test", "timed_out")], SUITES, "failed"),
        "stale": ([_check_run("Test", "stale")], SUITES, "failed"),
        "everything cancelled": ([_check_run("Test", "cancelled", OLD)], SUITES, "waiting"),
        "one cancelled check without a live twin": ([ok, _check_run("Lint", "cancelled")], SUITES, "waiting"),
        "check still running": ([ok, _check_run("Lint", None, status="in_progress")], SUITES, "waiting"),
        "suite still running": ([ok], running, "waiting"),
        "failure while the suite is running": ([_check_run("Test", "failure")], running, "waiting"),
        "no checks yet": ([], SUITES, "waiting"),
        "only push-only jobs": ([_check_run("release", "success")], SUITES, "waiting"),
        "skipped beside success": ([ok, _check_run("Commitlint", "skipped")], SUITES, "green"),
        "cancelled check whose only twin was skipped": (
            [ok, _check_run("Lint", "cancelled", OLD), _check_run("Lint", "skipped")], SUITES, "waiting"),
        "skipped in both the cancelled and the live run": (
            [ok, _check_run("Commitlint", "skipped", OLD), _check_run("Commitlint", "skipped")], SUITES, "green"),
        "suite missing from the API answer": ([_check_run("Test", "success", 99)], SUITES, "waiting"),
    }
    bad = []
    for label, (runs, suites, want) in cases.items():
        got = publish._judge_check_runs(runs, suites)[0]
        if got != want:
            bad.append(f"{label}: wanted {want}, got {got}")
    # The timeout message prints these names, so a failure must stay visible in it.
    names = publish._judge_check_runs([_check_run("Test", "failure")], running)[1]
    if names != ["Test=failure"]:
        bad.append(f"unfinished failure is not named: {names}")
    return f"FAIL: {'; '.join(bad)}" if bad else "PASS"

def check_unreadable_suites_return_none() -> str:
    """Unreadable check-suites yield None, so the caller polls instead of judging."""
    if not _gh_usable():
        return f"SKIP: {SKIP_REASON}"
    got = publish._ci_check_suites("Emasoft/this-repo-does-not-exist-amia-ci-test", UNKNOWN_SHA)
    return "PASS" if got is None else f"FAIL: returned {got!r} instead of None"


CHECKS = [
    "check_verdicts",
    "check_superseded_release_is_green",
    "check_unreadable_suites_return_none",
    "check_push_only_jobs_are_not_gates",
    "check_dry_run_does_not_poll",
    "check_green_commit_verifies",
    "check_unreadable_fails_closed",
    "check_unreadable_read_returns_none",
]


# ── pytest wrappers ──

try:
    import pytest  # pyright: ignore[reportMissingImports]

    @pytest.mark.parametrize("check_name", CHECKS)
    def test_ci_verification(check_name: str) -> None:
        outcome = globals()[check_name]()
        if outcome.startswith("SKIP:"):
            pytest.skip(outcome[5:].strip())
        assert outcome.startswith("PASS"), outcome

except ImportError:
    pass


# ── Standalone runner ──


def main() -> int:
    return run_table(CHECKS, lambda n: globals()[n](), lambda n: globals()[n].__doc__)


if __name__ == "__main__":
    sys.exit(main())
