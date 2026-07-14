from pathlib import Path

from vibe_audit.fixplan import write_fix_plan
from vibe_audit.report import load_report, write_badge, write_html, write_json
from vibe_audit.scan import scan


def test_report_artifacts_and_fix_plan(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("VIBE_AUDIT_FIXTURE_MODE", "1")
    report = scan("https://myapp.example")
    json_path = tmp_path / "vibe-audit-report.json"
    html_path = tmp_path / "vibe-audit-report.html"
    badge_path = tmp_path / "badge.svg"
    plan_path = tmp_path / "AGENTS-fix-plan.md"

    write_json(report, json_path)
    write_html(report, html_path)
    write_badge(report, badge_path)
    parsed = load_report(json_path)
    write_fix_plan(parsed, plan_path, agent="codex")

    assert parsed.score == 41
    assert "Vibe Audit Scorecard" in html_path.read_text()
    assert "41/100 F" in badge_path.read_text()
    assert "Preferred agent: `codex`" in plan_path.read_text()
