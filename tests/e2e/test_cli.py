from typer.testing import CliRunner

from vibe_audit.cli import app

runner = CliRunner()


def test_checks_command_lists_registry() -> None:
    result = runner.invoke(app, ["checks"])
    assert result.exit_code == 0
    assert "secrets/js-bundle" in result.stdout
    assert "repo/secrets" in result.stdout


def test_version_command() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == "0.1.0"
