# Delegation plan — align plugin with Claude Code 2.1.234 → 2.1.248

Units: 3 (gate open: 3 units, 17 files)

Scope note: 2.1.243 Sonnet-5 pricing and 2.1.238 `headersHelper` were already
landed in the previous pass (`scripts/cpv_token_cost.py`,
`tests/test_token_cost.py`, `scripts/validate_marketplace.py`) and are excluded
from every row below so no worker re-touches them.

| # | Unit | Files (mine) | Worker | Acceptance | Status |
|---|------|--------------|--------|------------|--------|
| 1 | Hook stdout JSON-safety audit vs 2.1.248 ("a stdout `{…}` that isn't valid JSON is now a hook ERROR"; invalid PreToolUse answers now surface a schema error) | `scripts/amia_pre_issue_close_hook.py`, `scripts/amia_stop_hook.py`, `scripts/amia_pre_push_hook.py` | worker-1 | Every stdout write from each hook is either (a) a single complete `json.dumps` payload or (b) non-`{`-leading prose; `uv run pytest tests/ -q -k hook` passes | verified |
| 2 | Adopt `experimental.cacheTtl` (2.1.248) on re-invoked agents only | `agents/*.md` (12 files) | worker-2 | Only agents plausibly re-invoked within one session carry `experimental.cacheTtl: "1h"`; one-shot agents untouched; every file still parses as valid YAML frontmatter | verified |
| 3 | Version-floor + install-docs refresh | `.claude-plugin/plugin.json`, `README.md` | worker-3 | plugin.json description names the correct CC floor for what the plugin actually uses; no doc claims `claude plugin update` needs a fully-qualified name (fixed 2.1.246) | verified |

## Evidence

Verified first-hand by the coordinator, not taken from worker self-reports.

- **U1 (hooks) — verified, no change needed.** Read `amia_stop_hook.py` L555-690 myself:
  the verbose BLOCKED banner and every per-category detail line carry
  `file=sys.stderr`; the only stdout write is a lone
  `print(json.dumps(response, indent=2))` at L568 — one complete JSON document,
  which is exactly what 2.1.248 now requires. Worker-1 read all three files in
  full and found 12 stdout writes, 0 broken. `git diff --name-only` confirms it
  changed nothing, so its "0 fixed" is corroborated by the absence of a diff
  rather than by its own claim.
- **U2 (cacheTtl) — verified, 10/13 agents.** The adversarial fork flagged a
  nested-vs-flat trap: a flat `experimental.cacheTtl:` key would pass a YAML
  check as a valid string while Claude Code never reads it. Checked the parsed
  type myself — all 10 changed files yield a **dict** `{'cacheTtl': '1h'}`, and
  the 3 one-shot agents (main-agent, deployer, releaser) yield `None`. Repo has
  13 agent files, not the 12 the ledger first said.
- **U2 older-CC safety — settled by running an older Claude Code, after two
  weaker arguments were rejected.** The question that matters is not whether the
  key works on 2.1.248 but whether it BREAKS installs below it, since the plugin
  keeps a 2.1.132 floor.
  - Weak argument 1 (initially DISMISSED ON A FALSE BASIS, then reinstated):
    "this repo already ships non-standard keys, so unknown keys are tolerated."
    It was waved off as not like-for-like because those keys are "top-level
    scalars" while `experimental` is a nested map. **That sentence was wrong.**
    Measured: every agent's frontmatter already carries `triggers` and
    `auto_skills` as nested lists, so the repo has been shipping nested
    non-standard keys all along and the analogy WAS like-for-like. Still only
    circumstantial, but it pointed the right way and was rejected on a fact
    never checked.
  - Weak argument 2: "a probe on 2.1.248 loads clean." That is the one version
    where the key is known-handled, so it says nothing about older ones. Worse,
    a clean grep for `error|invalid|warn` proves only "does not crash";
    "ignored" and "silently discarded" produce the identical clean signal.
  - Weak argument 3: "`grep -ic ttl-probe` returned 1, so it loaded." A match
    COUNT is not the matched LINE — a registration log and a
    "skipping … bad frontmatter" notice both score 1. Reading the lines settled
    it: the hits are at the tail, inside the model's own enumeration of usable
    agent types, beside real agents like `spark` and `scout`.
  - Missing negative control, then added: with only a probe and a no-key
    control, a hit for both calibrates nothing, because what REJECTION looks
    like was never established. Added `ttl-broken.md` (unterminated quote in
    `description`, so genuinely invalid YAML). It is ABSENT from the listing on
    every version tested while the probe is present — so a rejected agent
    silently vanishes, and the probe's presence therefore means accepted.
  - What actually settled it: installed pinned Claude Code into `/tmp` via
    `npm i --prefix … @anthropic-ai/claude-code@<version>` plus a manual
    `node install.cjs` (plain `npx` skips the postinstall that fetches the
    native binary), then ran `--debug -p` in a scratch project holding the three
    agents. Tested BOTH ENDS of the plugin's stated support range, not one
    point: **2.1.132** (the declared floor) and **2.1.240** (eight versions
    before the feature existed), plus 2.1.248. On all three: exit 0, `ttl-probe`
    and `ttl-control` in the answer, `ttl-broken` absent. So an older Claude
    Code loads the agent unchanged and simply does not act on the key — the
    plugin is not broken below 2.1.248, and the hard floor correctly stays at
    2.1.132. Versions between the endpoints are inferred, not tested.
  - Two harness bugs hit on the way, neither a plugin defect: `--agents <dir>`
    takes JSON rather than a directory, and plain `npx` skips the postinstall
    that fetches the native binary. Both were diagnosed by reading the FULL
    captured output — the first attempt `tail -2`'d the error and showed only
    its last line, which is the failure mode `never-tail-on-error-messages`
    exists to prevent.
- **U3 (version floor) — re-decided AFTER U2 landed.** Worker-3 returned NO-OP
  on the grounds that "nothing on disk consumes 2.1.246-248 features", but it
  ran concurrently with worker-2, which was creating exactly that dependency,
  and its brief forbade it from reading `agents/`. That made its answer a
  function of scheduling — the one real unit-independence hazard in this plan.
  Re-answered against the landed tree: the hard floor stays 2.1.132 (the key is
  ignored, not rejected, below 2.1.248 — so raising it would exclude users over
  a hazard that does not exist), and the description now states where the hint
  takes effect. README genuinely needed nothing: it makes no claim that
  `claude plugin update` requires a fully-qualified name.
- **Excluded from this pass, unchanged:** `cpv_token_cost.py`,
  `test_token_cost.py`, `validate_marketplace.py` (landed in the prior pass; no
  worker owned them, and the diff confirms they were not re-touched).
