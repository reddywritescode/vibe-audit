# Spec 03 — Vibe Audit (URL-first)

> Inherits `00-spec-conventions.md`. Slug: `vibe-audit`. Stack: Python 3.12.

---

## Section 1 — Product definition & competitive wedge

- **One-line pitch:** You vibe-coded it. Audit it before the internet does.
- **Description:** A security auditor for AI-generated apps that scans the **deployed URL** the way an
  attacker would — downloading JS bundles for exposed secrets, testing Supabase/Firebase RLS, checking
  security headers, probing unauthenticated endpoints — then optionally opens fix PRs through the user's
  own coding agent. Produces a shareable 0-100 scorecard.
- **Target user:** solo builders shipping Lovable/Bolt/Cursor/v0/Replit-generated apps; agencies
  auditing client apps.
- **Wedge:** OSS competitors (vibe-audit by ApacheWang, two VibeScans, VibeSec, Vibecheck) are all
  **repo/source-scan** tools; the hosted Vibe App Scanner is URL-based but closed. Wedge = open-source
  **URL-first** (no repo access needed — scan what's actually live) **plus** a fix loop that hands
  findings to the user's coding agent as a task file. None combine both.
- **Dataset evidence:** Security topic n=4 with median 266 upvotes (most underserved high-engagement
  topic). Astra Autonomous Pentest (400u) used the "find, validate, and **fix**" framing. superlog
  (431u) "Make your product bug-free." External: Georgia Tech tracked 35 CVEs from AI-generated code in
  March 2026 (up from 6 in January).

---

## Section 2 — v1 scope & non-goals

**Features:**
1. **URL scan** — Given a deployed URL, When `vibe-audit scan <url>`, Then the tool crawls same-origin
   pages up to a cap, downloads JS bundles, runs the check suite, and emits a scored JSON + terminal
   report.
2. **Check suite (deployed-app class):** exposed secrets in client JS (AWS/OpenAI/Stripe/DB URLs via
   pattern + entropy), Supabase RLS open test-mode, Firebase open rules, missing security headers, CORS
   `*`, source maps exposed, debug endpoints, open redirects, verbose error leakage.
3. **Scorecard** — 0-100 with letter grade, per-category breakdown, shareable HTML + SVG badge.
4. **Fix loop** — `vibe-audit fix` writes an `AGENTS-fix-plan.md` task file (findings → remediation
   steps) that Claude Code/Codex/Cursor can execute; optional `--open-pr` uses the local `gh` CLI.
5. **CI mode** — GitHub Action; `--fail-under <score>` exits non-zero to gate deploys.
6. **Optional repo mode** — if pointed at a local repo path, also runs the secret/config source checks
   (complementary, not primary).

**Non-goals:**
- Not a full DAST/pentest platform (no exploit generation, no auth fuzzing beyond header/RLS checks).
- No account/login-walled scanning in v1 (unauthenticated surface only).
- Not a SAST engine for arbitrary languages; source mode is limited to secret/config idioms.
- No hosted dashboard/service; local + CI only.

---

## Section 3 — Customer personas & all interaction flows

**Personas:** **Builder Bea** (shipped a Lovable app, wants a safety check before sharing),
**Agency Arun** (audits many client URLs, needs CI + scores), **Agent** (runs the fix plan).

**Flows:**
- **F0 Install/first run:** `pipx install vibe-audit` (or `uvx vibe-audit`) → `vibe-audit scan <url>`
  works with zero config; first run writes no state unless `--out` given.
- **F1 Scan a URL:** crawl → checks → prints table + score → writes `vibe-audit-report.json` +
  `vibe-audit-report.html`.
- **F2 Share scorecard:** `--badge badge.svg` emits a score badge; HTML report is self-contained.
- **F3 Fix loop:** `vibe-audit fix --report vibe-audit-report.json` → writes `AGENTS-fix-plan.md`;
  user (or agent) runs their coding agent against it; `--open-pr` opens a PR via `gh`.
- **F4 CI gate:** GitHub Action runs `vibe-audit scan $URL --fail-under 70`; build fails if below.
- **Edge:** unreachable URL → clear error, exit 5; SPA with heavy JS → headless render fallback
  (Playwright) when `--render`; huge site → crawl cap (default 25 pages) with note; no findings → score
  100, "clean" report.
- **Error/recovery:** invalid URL `400`/exit 2; rate-limited target → backoff + partial report flagged;
  Playwright missing when `--render` → actionable install hint, exit 6.
- **Config change:** `.vibe-audit.yaml` to tune checks/allowlist/baseline → re-run.
- **Upgrade:** `pipx upgrade vibe-audit`; report schema versioned (`schema_version`), old reports still
  render.
- **Uninstall/export:** reports are plain files the user owns; `pipx uninstall vibe-audit`.

---

## Section 4 — Golden-path terminal transcripts

**T1 Scan (findings)**
```
$ vibe-audit scan https://myapp.example
vibe-audit 0.1.0  scanning https://myapp.example (crawl cap 25)
  ✖ secrets/js-bundle        Stripe live key in /assets/index-4f2.js         [critical]
  ✖ db/supabase-rls          Table `profiles` readable anon                  [critical]
  ⚠ headers/csp              No Content-Security-Policy                       [medium]
  ⚠ config/sourcemap         Source map exposed: /assets/index-4f2.js.map    [low]
Score: 41/100 (F)   3 categories failing
Report: vibe-audit-report.json, vibe-audit-report.html
$ echo $?
0
```
**T2 CI gate (failure transcript)**
```
$ vibe-audit scan https://myapp.example --fail-under 70
Score: 41/100 (F) — below threshold 70
$ echo $?
1
```
**T3 Fix plan**
```
$ vibe-audit fix --report vibe-audit-report.json
wrote AGENTS-fix-plan.md (4 findings, 4 remediation tasks)
next: run your coding agent on AGENTS-fix-plan.md, or re-run with --open-pr
```
**T4 Clean**
```
$ vibe-audit scan https://secure.example
Score: 100/100 (A) — no issues found
```

---

## Section 5 — Complete API surface

### 5a REST — N/A in v1 (CLI/library tool). `--serve` reserved (seed issue).

### 5b CLI (`vibe-audit`, Typer)
```
vibe-audit scan <url> [--render] [--max-pages 25] [--out DIR] [--badge FILE]
                      [--fail-under N] [--format table|json] [--config FILE]
vibe-audit fix --report FILE [--open-pr] [--agent claude|codex|cursor]
vibe-audit checks               # list checks with ids/severity
vibe-audit repo <path>          # source-mode secret/config scan
vibe-audit version
```
Exit: 0 ok, 1 below `--fail-under`, 2 bad usage, 5 target unreachable, 6 missing optional dep.

### 5c MCP tools
`scan_url({url,max_pages?,render?}) -> report`, `list_checks() -> [check]`,
`make_fix_plan({report}) -> {path,tasks}`. (Lets an agent audit its own deployed output.)

### 5d Webhooks — N/A. CI integration is via exit code + JSON artifact.

### 5e SDK (Python library)
```python
from vibe_audit import scan, Report
report: Report = scan("https://myapp.example", max_pages=25, render=False)
report.score  # int 0-100
report.findings  # list[Finding]
report.to_html(path); report.badge_svg(path)
```

### 5f Error taxonomy
| code | exit | meaning |
|---|---|---|
| `ok` | 0 | completed (findings may exist) |
| `below_threshold` | 1 | score < --fail-under |
| `usage_error` | 2 | bad args/URL |
| `unreachable` | 5 | target not reachable |
| `missing_dependency` | 6 | --render needs Playwright |
Finding schema: `{id, category, severity(critical|high|medium|low), title, evidence, url, remediation}`.

---

## Section 6 — Architecture & pinned stack

Python 3.12 / Typer (CLI) / Pydantic v2 (schemas) / httpx (fetch) / selectolax (HTML parse) /
detect-secrets-style regex+Shannon-entropy for secrets / Playwright (optional, `--render`) / Jinja2
(HTML report) / pytest / uv (packaging) / ruff (lint+format).
```mermaid
flowchart LR
  URL --> Crawl[Crawler httpx]
  Crawl --> Assets[JS/asset fetch]
  Crawl --> Checks[Check registry]
  Assets --> Checks
  Checks --> Score[Scorer]
  Score --> Report[JSON/HTML/SVG]
  Report --> Fix[Fix-plan writer]
```
Checks are a plugin registry (`vibe_audit/checks/*.py`), each returning `list[Finding]`; scoring =
weighted by severity. Rationale: registry keeps checks additive and community-contributable.

---

## Section 7 — Data model

No DB. Artifacts on disk:
- `vibe-audit-report.json` — `{schema_version, url, scanned_at, score, grade, findings[], pages[],
  checks_run[]}`.
- `vibe-audit-report.html` — self-contained Jinja2 render.
- `badge.svg` — score badge.
- `AGENTS-fix-plan.md` — markdown task list (per finding: what/where/why/fix steps).
- `.vibe-audit-baseline.json` (optional) — accepted findings to suppress in CI.

---

## Section 8 — Config & baseline schemas

`.vibe-audit.yaml`:
```yaml
max_pages: 25
render: false
checks:
  disable: [config/sourcemap]        # by id
severity_weights: { critical: 40, high: 20, medium: 8, low: 2 }
allowlist_secrets: [pk_test_]        # known-safe prefixes
fail_under: 70
```
**Invalid:** `max_pages: 0` → `config invalid: max_pages must be >= 1` (exit 2).
Baseline file suppresses listed finding ids in CI (`--baseline`).

---

## Section 9 — Security & threat model

- **Scanner-of-scanners caution:** vibe-audit only issues GET/HEAD to same-origin + referenced assets;
  no exploitation, no writes, respects `--max-pages`; honors robots by default (`--ignore-robots` opt).
- **Threats:** (1) *SSRF/abuse — pointing scanner at internal hosts* → block private/metadata IP ranges
  unless `--allow-private`. (2) *secret leakage in reports* → the report stores masked evidence
  (first/last 4 chars) not full secrets; full value never written. (3) *malicious target serving huge
  payloads* → per-asset size cap + total time budget.
- Never logged/stored: full secret values; only masked evidence.

---

## Section 10 — Test plan & hard gates

- **Unit:** each check against fixture HTML/JS (positive + negative); entropy detector; scorer;
  masking; baseline suppression.
- **Integration:** local fixture site (static server in test) with seeded vulns → full scan → asserted
  score + findings; `--fail-under` exit codes; HTML/SVG render smoke.
- **E2E:** reproduce T1-T4 against the fixture site.
- **Litmus:** `examples/litmus/` — 30 vulnerable-app fixtures across categories (secrets, RLS, headers,
  CORS, sourcemap, redirect, error-leak, clean) with expected findings; a test asserts detection recall.
- **Gate:** `uv sync`, `ruff check`, `ruff format --check`, `pytest -m "not render"`,
  `pytest -m render` (Playwright installed in CI), fixture e2e. Coverage 80% on `vibe_audit/checks`.

---

## Section 11 — Observability & ops

CLI structured logging to stderr (`--log-format json`); progress to stderr, results to stdout so
piping works. No server, so no health endpoint (unless `--serve` seed issue implemented). Deterministic
exit codes are the ops contract for CI.

---

## Section 12 — Packaging & release

PyPI `vibe-audit` (console_scripts `vibe-audit`); `pipx install vibe-audit` / `uvx vibe-audit`.
Published GitHub Action `vibe-audit/scan-action` (composite) wrapping the CLI. Docker image
(python:3.12-slim + Playwright optional layer). Release workflow on tag → build sdist/wheel → publish
PyPI → GH Release + changelog → push action tag.

---

## Section 13 — Repo layout & governance

```
vibe-audit/
  vibe_audit/{__init__,cli,scan,crawler,scorer,report,fixplan,mcp_server,config}.py
  vibe_audit/checks/{__init__,secrets_js,supabase_rls,firebase_rules,headers,cors,sourcemap,
                     open_redirect,error_leak,repo_secrets}.py
  templates/report.html.j2  templates/badge.svg.j2
  tests/{unit,integration,e2e}/  examples/{litmus,quickstart}/
  action.yml   docs/  launch-assets/product-hunt/
  Dockerfile docker-compose.yml pyproject.toml
  README.md LICENSE CHANGELOG.md CONTRIBUTING.md CODE_OF_CONDUCT.md SECURITY.md DECISIONS.md
  .env.example .gitignore .github/{workflows/{ci,release}.yml,ISSUE_TEMPLATE/*}
```
ruff, MIT.

---

## Section 14 — README & docs

README hero "You vibe-coded it. Audit it before the internet does."; quickstart = T1; the shareable
badge shown; comparison table (Vibe Audit vs vibe-audit/ApacheWang vs VibeScan vs Vibecheck vs Vibe App
Scanner — columns: URL-first, source mode, fix loop, CI action, open-source, deployed-app checks).
docs/index.html: Problem (40-62% of AI code has vulns; CVE growth stat), how the URL-first scan works,
sample scorecard, fix loop, CI setup, comparison, FAQ.

---

## Section 15 — Product Hunt launch kit

- **Tagline:** "You vibe-coded it. Audit it before the internet does."
- **Gallery:** (1) hero + big score dial (41/100); (2) terminal findings table; (3) the shareable HTML
  scorecard; (4) `AGENTS-fix-plan.md` → PR; (5) GitHub Action gating a deploy.
- **generate_assets.mjs:** Playwright renders the HTML report + terminal mock to PNGs, deterministic.
- **Demo (45s):** scan a deliberately-vulnerable demo URL → show critical secret finding → generate fix
  plan → run agent → re-scan → score jumps to 90+.
- **Seed issues:** authenticated-scan support; Netlify/Vercel platform fingerprints; more RLS providers;
  SARIF output; `--serve` mode.

---

## Section 16 — Single build checklist (one phase)

1. Scaffold tree + pyproject + ruff + CI skeleton.
2. Pydantic models: `Finding`, `Report`, config, baseline.
3. Crawler (httpx, same-origin, cap, robots) + optional Playwright render.
4. Check registry + all v1 checks (Section 2) against fixtures.
5. Scorer (severity weights) + grade.
6. Report writer: JSON + Jinja2 HTML + SVG badge.
7. Fix-plan writer (`AGENTS-fix-plan.md`) + `--open-pr` via `gh`.
8. CLI (Typer) with all commands + exit codes; `--fail-under` gate.
9. Repo (source) mode secret/config checks.
10. MCP server (scan_url/list_checks/make_fix_plan).
11. SDK surface (`from vibe_audit import scan`).
12. Litmus fixtures (30) + recall test.
13. Tests unit/integration/e2e reproducing T1-T4.
14. `action.yml` composite GitHub Action + Docker.
15. PyPI packaging + release workflow.
16. README + docs + launch assets + generator + governance + DECISIONS.md.

**Verification gate:**
```
uv sync
ruff check . && ruff format --check .
pytest -m "not render" && pytest -m render
python scripts/verify_transcripts.py   # T1-T4 against fixture site
docker build -t vibe-audit .
```

---

## Section 17 — Decisions ledger

| Decision | Value |
|---|---|
| Distribution | PyPI + pipx/uvx + Docker + GH Action |
| Crawl cap | 25 pages default |
| Render | off by default (httpx), Playwright when `--render` |
| Robots | honored by default |
| Private IPs | blocked unless `--allow-private` |
| Secret evidence | masked (first/last 4), full value never stored |
| Score weights | crit 40 / high 20 / med 8 / low 2, floor 0 |
| Fail-under default | none (CI sets it) |
| Fix agent default | claude (configurable) |
| Report schema | versioned `schema_version` |
| State | none (plain-file artifacts) |
| Telemetry | none |
| License | MIT |
| Python min | 3.12 |
