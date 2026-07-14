import os

from vibe_audit.scan import scan


def test_fixture_scan_finds_expected_vulnerabilities(monkeypatch) -> None:
    monkeypatch.setenv("VIBE_AUDIT_FIXTURE_MODE", "1")
    report = scan("https://myapp.example")
    assert report.score == 41
    assert {finding.id for finding in report.findings} == {
        "secrets/js-bundle",
        "db/supabase-rls",
        "headers/csp",
        "config/sourcemap",
    }


def test_fixture_clean_scan(monkeypatch) -> None:
    monkeypatch.setenv("VIBE_AUDIT_FIXTURE_MODE", "1")
    report = scan("https://secure.example")
    assert report.score == 100
    assert report.findings == []
    assert "VIBE_AUDIT_FIXTURE_MODE" in os.environ
