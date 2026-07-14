from __future__ import annotations

from vibe_audit.checks import (
    cors,
    error_leak,
    firebase_rules,
    headers,
    open_redirect,
    repo_secrets,
    secrets_js,
    sourcemap,
    supabase_rls,
)
from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

CHECK_MODULES = [
    secrets_js,
    supabase_rls,
    firebase_rules,
    headers,
    cors,
    sourcemap,
    open_redirect,
    error_leak,
]


def list_checks() -> list[CheckInfo]:
    return [module.INFO for module in CHECK_MODULES] + [repo_secrets.INFO]


def run_checks(crawl: CrawlResult, disabled: set[str] | None = None) -> tuple[list[Finding], list[str]]:
    disabled = disabled or set()
    findings: list[Finding] = []
    checks_run: list[str] = []
    for module in CHECK_MODULES:
        if module.INFO.id in disabled:
            continue
        checks_run.append(module.INFO.id)
        findings.extend(module.run(crawl))
    return findings, checks_run
