from vibe_audit.models import Finding
from vibe_audit.scorer import score_findings


def finding(severity: str) -> Finding:
    return Finding(
        id=f"test/{severity}",
        category="test",
        severity=severity,  # type: ignore[arg-type]
        title="finding",
        evidence="evidence",
        url="https://example.test",
        remediation="fix it",
    )


def test_clean_score_is_a() -> None:
    assert score_findings([]) == (100, "A")


def test_golden_fixture_score_math() -> None:
    findings = [finding("critical"), finding("critical"), finding("medium"), finding("low")]
    assert score_findings(findings) == (41, "F")
