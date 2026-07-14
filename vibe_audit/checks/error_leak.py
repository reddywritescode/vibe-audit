from __future__ import annotations

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="errors/verbose-leak",
    severity="medium",
    description="Detect verbose framework or stack traces in HTML and JavaScript.",
)


def run(crawl: CrawlResult) -> list[Finding]:
    haystacks = list(crawl.html.items()) + [(asset.url, asset.body) for asset in crawl.assets]
    needles = ["traceback (most recent call last)", "stack trace", "prisma.clientknownrequesterror"]
    for url, body in haystacks:
        lowered = body.lower()
        if any(needle in lowered for needle in needles):
            return [
                Finding(
                    id=INFO.id,
                    category="errors",
                    severity="medium",
                    title="Verbose error leakage",
                    evidence="framework stack trace text found",
                    url=url,
                    remediation="Return generic errors to users and ship detailed traces only to private logs.",
                )
            ]
    return []
