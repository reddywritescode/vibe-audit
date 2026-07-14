from __future__ import annotations

import subprocess
from pathlib import Path

from vibe_audit.models import Report


def write_fix_plan(report: Report, path: str | Path = "AGENTS-fix-plan.md", agent: str = "claude") -> Path:
    destination = Path(path)
    lines = [
        "# AGENTS Fix Plan",
        "",
        f"Target: `{report.url}`",
        f"Score: {report.score}/100 ({report.grade})",
        f"Preferred agent: `{agent}`",
        "",
        "Run these remediation tasks, then re-run `vibe-audit scan`.",
        "",
    ]
    for index, finding in enumerate(report.findings, start=1):
        lines.extend(
            [
                f"## {index}. {finding.title}",
                "",
                f"- Check: `{finding.id}`",
                f"- Severity: `{finding.severity}`",
                f"- Evidence: `{finding.evidence}`",
                f"- URL: `{finding.url}`",
                f"- Remediation: {finding.remediation}",
                "",
                "Acceptance:",
                f"- A re-scan no longer reports `{finding.id}` for this evidence.",
                "- The fix avoids storing secrets or sensitive config in client-side bundles.",
                "",
            ]
        )
    destination.write_text("\n".join(lines).strip() + "\n")
    return destination


def open_pr(plan_path: str | Path) -> None:
    subprocess.run(
        ["gh", "pr", "create", "--fill", "--body-file", str(plan_path)],
        check=True,
    )
