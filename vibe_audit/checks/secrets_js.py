from __future__ import annotations

import math
import re

from vibe_audit.crawler import CrawlResult
from vibe_audit.models import CheckInfo, Finding

INFO = CheckInfo(
    id="secrets/js-bundle",
    severity="critical",
    description="Detect exposed API keys and high-entropy client-side secrets in JavaScript bundles.",
)

PATTERNS = [
    ("Stripe live key", re.compile(r"sk_live_[A-Za-z0-9]{16,}")),
    ("OpenAI API key", re.compile(r"sk-[A-Za-z0-9]{32,}")),
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Database URL", re.compile(r"postgres(?:ql)?://[^'\"\s]+")),
]


def entropy(value: str) -> float:
    if not value:
        return 0.0
    counts = {char: value.count(char) for char in set(value)}
    return -sum((count / len(value)) * math.log2(count / len(value)) for count in counts.values())


def mask_secret(value: str) -> str:
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}...{value[-4:]}"


def run(crawl: CrawlResult) -> list[Finding]:
    findings: list[Finding] = []
    for asset in crawl.assets:
        for title, pattern in PATTERNS:
            match = pattern.search(asset.body)
            if not match:
                continue
            secret = match.group(0)
            if secret.startswith("pk_test_"):
                continue
            findings.append(
                Finding(
                    id=INFO.id,
                    category="secrets",
                    severity="critical",
                    title=f"{title} in {asset.url.replace('https://myapp.example', '')}",
                    evidence=mask_secret(secret),
                    url=asset.url,
                    remediation="Move the secret server-side, rotate it, and expose only publishable public keys.",
                )
            )
            return findings
        token_match = re.search(r"[A-Za-z0-9_\-]{40,}", asset.body)
        if token_match and entropy(token_match.group(0)) >= 4.5:
            findings.append(
                Finding(
                    id=INFO.id,
                    category="secrets",
                    severity="critical",
                    title=f"High-entropy token in {asset.url}",
                    evidence=mask_secret(token_match.group(0)),
                    url=asset.url,
                    remediation="Review the token, rotate if sensitive, and remove it from client bundles.",
                )
            )
            return findings
    return findings
