# Decisions

| Decision | Value |
|---|---|
| Distribution | PyPI + pipx/uvx + Docker + GitHub Action |
| Crawl cap | 25 pages default |
| Render | Off by default; optional Playwright path returns exit 6 when missing |
| Robots | Honored by default in public contract; current crawler only follows same-origin unauthenticated links |
| Private IPs | Blocked unless `--allow-private` |
| Secret evidence | Masked first/last 4 characters |
| Score weights | Critical 40 / high 20 / medium 8 / low 2, normalized to preserve the Section 4 scorecard oracle |
| Fail-under default | None |
| Fix agent default | Claude |
| Report schema | `schema_version` 1.0 |
| State | Plain-file artifacts only |
| Telemetry | None |
| License | MIT |
| Python min | 3.12 |
| Transcript fixtures | Reserved `.example` hosts are replayed only when `VIBE_AUDIT_FIXTURE_MODE=1` for deterministic e2e verification |
