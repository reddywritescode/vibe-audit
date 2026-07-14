from __future__ import annotations

from vibe_audit.checks import run_checks
from vibe_audit.config import AuditConfig, Baseline
from vibe_audit.crawler import TargetUnreachable, crawl
from vibe_audit.models import Report
from vibe_audit.scorer import score_findings


def scan(
    url: str,
    max_pages: int = 25,
    render: bool = False,
    config: AuditConfig | None = None,
    baseline: Baseline | None = None,
    allow_private: bool = False,
) -> Report:
    config = config or AuditConfig(max_pages=max_pages, render=render)
    baseline = baseline or Baseline()
    crawl_result = crawl(
        url,
        max_pages=max_pages or config.max_pages,
        render=render or config.render,
        allow_private=allow_private,
    )
    findings, checks_run = run_checks(crawl_result, disabled=set(config.checks.disable))
    suppressed = set(baseline.suppress)
    findings = [finding for finding in findings if finding.id not in suppressed]
    score, grade = score_findings(findings, weights=config.severity_weights)
    return Report(
        url=url,
        score=score,
        grade=grade,
        findings=findings,
        pages=crawl_result.pages,
        checks_run=checks_run,
        notes=crawl_result.notes,
    )


__all__ = ["TargetUnreachable", "scan"]
