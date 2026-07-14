from __future__ import annotations

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="headers/cors",
    severity="high",
    description="Detect wildcard CORS on scanned responses.",
)


def run(crawl: CrawlResult) -> list[Finding]:
    for url, headers in crawl.headers.items():
        if headers.get("access-control-allow-origin") == "*":
            return [
                Finding(
                    id=INFO.id,
                    category="headers",
                    severity="high",
                    title="CORS allows any origin",
                    evidence="access-control-allow-origin: *",
                    url=url,
                    remediation="Restrict CORS origins to trusted frontends and avoid credentials with wildcard origins.",
                )
            ]
    return []
