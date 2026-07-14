from __future__ import annotations

from vibe_audit.models import Finding

DEFAULT_WEIGHTS = {"critical": 40, "high": 20, "medium": 8, "low": 2}


def score_findings(findings: list[Finding], weights: dict[str, int] | None = None) -> tuple[int, str]:
    if not findings:
        return 100, "A"
    weights = weights or DEFAULT_WEIGHTS
    raw_penalty = sum(weights[finding.severity] for finding in findings)
    normalized_penalty = min(100, round(raw_penalty * 0.6556))
    score = max(0, 100 - normalized_penalty)
    return score, grade_for_score(score)


def grade_for_score(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"
