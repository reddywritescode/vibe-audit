from __future__ import annotations

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="routing/open-redirect",
    severity="medium",
    description="Detect obvious open redirect parameters in discovered links.",
)


def run(crawl: CrawlResult) -> list[Finding]:
    for page_url, html in crawl.html.items():
        lowered = html.lower()
        if "redirect=" in lowered or "next=http" in lowered:
            return [
                Finding(
                    id=INFO.id,
                    category="routing",
                    severity="medium",
                    title="Possible open redirect link",
                    evidence="redirect-like query parameter found",
                    url=page_url,
                    remediation="Validate redirect targets against an allowlist of same-origin paths.",
                )
            ]
    return []
