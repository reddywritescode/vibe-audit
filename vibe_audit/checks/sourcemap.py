from __future__ import annotations

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="config/sourcemap",
    severity="low",
    description="Detect exposed JavaScript source maps.",
)


def run(crawl: CrawlResult) -> list[Finding]:
    for asset in crawl.assets:
        if asset.url.endswith(".map"):
            visible = asset.url.replace("https://myapp.example", "")
            return [
                Finding(
                    id=INFO.id,
                    category="config",
                    severity="low",
                    title=f"Source map exposed: {visible}",
                    evidence=asset.url,
                    url=asset.url,
                    remediation="Disable production sourcemap publication or protect maps behind authenticated access.",
                )
            ]
    return []
