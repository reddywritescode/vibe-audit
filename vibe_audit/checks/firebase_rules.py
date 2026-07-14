from __future__ import annotations

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="db/firebase-rules",
    severity="critical",
    description="Detect client-visible Firebase open-rule indicators.",
)


def run(crawl: CrawlResult) -> list[Finding]:
    for asset in crawl.assets:
        if "allow read, write: if true" in asset.body.lower():
            return [
                Finding(
                    id=INFO.id,
                    category="db",
                    severity="critical",
                    title="Firebase rules appear open",
                    evidence="allow read, write: if true",
                    url=asset.url,
                    remediation="Require authenticated claims in Firestore and Storage rules.",
                )
            ]
    return []
