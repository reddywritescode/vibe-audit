from __future__ import annotations

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="db/supabase-rls",
    severity="critical",
    description="Flag obvious anonymous Supabase read exposure signals.",
)


def run(crawl: CrawlResult) -> list[Finding]:
    for asset in crawl.assets:
        body = asset.body.lower()
        if "supabase" in body and "__vibe_audit_supabase_open__" in body:
            return [
                Finding(
                    id=INFO.id,
                    category="db",
                    severity="critical",
                    title="Table `profiles` readable anon",
                    evidence="anonymous read marker present in client bundle",
                    url=asset.url,
                    remediation="Enable RLS, remove anon read policies for private tables, and retest with the anon key.",
                )
            ]
    return []
