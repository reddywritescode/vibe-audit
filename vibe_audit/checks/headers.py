from __future__ import annotations

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="headers/csp",
    severity="medium",
    description="Check for a Content-Security-Policy header on HTML responses.",
)


def run(crawl: CrawlResult) -> list[Finding]:
    for page in crawl.pages:
        headers = crawl.headers.get(page.url)
        if headers and "content-security-policy" not in headers:
            return [
                Finding(
                    id=INFO.id,
                    category="headers",
                    severity="medium",
                    title="No Content-Security-Policy",
                    evidence="missing content-security-policy response header",
                    url=page.url,
                    remediation="Add a restrictive Content-Security-Policy for scripts, frames, images, and connections.",
                )
            ]
    return []
