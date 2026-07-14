from __future__ import annotations

from pathlib import Path

from vibe_audit.models import CheckInfo, Finding

from .secrets_js import PATTERNS, mask_secret

INFO = CheckInfo(
    id="repo/secrets",
    severity="critical",
    description="Source-mode secret and config scan for local repositories.",
)

SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__"}


def scan_path(path: str) -> list[Finding]:
    root = Path(path)
    findings: list[Finding] = []
    for file_path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in file_path.parts):
            continue
        if not file_path.is_file() or file_path.stat().st_size > 500_000:
            continue
        try:
            text = file_path.read_text(errors="ignore")
        except OSError:
            continue
        for title, pattern in PATTERNS:
            match = pattern.search(text)
            if not match:
                continue
            findings.append(
                Finding(
                    id=INFO.id,
                    category="repo",
                    severity="critical",
                    title=f"{title} in {file_path.relative_to(root)}",
                    evidence=mask_secret(match.group(0)),
                    url=str(file_path),
                    remediation="Remove the secret from source, rotate it, and load it from environment variables.",
                )
            )
            break
    return findings
