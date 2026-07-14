# Vibe Audit

You vibe-coded it. Audit it before the internet does.

[![CI](https://github.com/vibe-audit/vibe-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/vibe-audit/vibe-audit/actions)
[![PyPI](https://img.shields.io/pypi/v/vibe-audit.svg)](https://pypi.org/project/vibe-audit/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Vibe Audit is an open-source, URL-first security auditor for AI-generated apps. It scans the deployed surface an attacker sees: JavaScript bundles, unauthenticated routes, Supabase/Firebase exposure signals, security headers, CORS, source maps, redirect parameters, and verbose error leakage. It then writes a scored JSON report, a self-contained HTML scorecard, an SVG badge, and an `AGENTS-fix-plan.md` that a coding agent can execute.

No telemetry. No hosted dashboard. Reports are plain files you own.

## 60-second quickstart

```bash
pipx install vibe-audit
vibe-audit scan https://myapp.example
```

Expected first scan shape:

```text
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

Generate a fix plan:

```bash
vibe-audit fix --report vibe-audit-report.json
```

```text
wrote AGENTS-fix-plan.md (4 findings, 4 remediation tasks)
next: run your coding agent on AGENTS-fix-plan.md, or re-run with --open-pr
```

Gate a deploy in CI:

```bash
vibe-audit scan "$URL" --fail-under 70
```

## CLI

```text
vibe-audit scan <url> [--render] [--max-pages 25] [--out DIR] [--badge FILE]
                      [--fail-under N] [--format table|json] [--config FILE]
vibe-audit fix --report FILE [--open-pr] [--agent claude|codex|cursor]
vibe-audit checks
vibe-audit repo <path>
vibe-audit version
```

Exit codes: `0` completed, `1` below threshold, `2` usage/config error, `5` unreachable target, `6` missing optional render dependency.

## Config

```yaml
max_pages: 25
render: false
checks:
  disable: [config/sourcemap]
severity_weights: { critical: 40, high: 20, medium: 8, low: 2 }
allowlist_secrets: [pk_test_]
fail_under: 70
```

Discovery order is `--config`, `./vibe-audit.config.yaml`, `./vibe-audit.config.json`, `$XDG_CONFIG_HOME/vibe-audit/config.yaml`, then built-in defaults.

## Comparison

| Tool | URL-first | Source mode | Fix loop | CI action | Open-source | Deployed-app checks |
|---|---:|---:|---:|---:|---:|---:|
| Vibe Audit | yes | yes | yes | yes | yes | yes |
| vibe-audit by ApacheWang | no | yes | no | no | yes | limited |
| VibeScan | no | yes | no | partial | yes | limited |
| Vibecheck | no | yes | no | no | yes | limited |
| Vibe App Scanner | yes | no | no | hosted | no | yes |

## Python SDK

```python
from vibe_audit import scan

report = scan("https://myapp.example", max_pages=25, render=False)
print(report.score)
report.to_html("vibe-audit-report.html")
report.badge_svg("badge.svg")
```

## MCP tools

`vibe_audit.mcp_server` exposes `scan_url`, `list_checks`, and `make_fix_plan` over a minimal JSON-lines protocol so coding agents can audit their deployed output and request a task file.

## Security model

Vibe Audit only issues GET requests to same-origin pages and referenced assets. Private and metadata IP ranges are blocked unless `--allow-private` is set. Full secret values are masked before being written to reports.
