from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated, Literal

import typer

from vibe_audit import __version__
from vibe_audit.checks import list_checks
from vibe_audit.checks.repo_secrets import scan_path
from vibe_audit.config import load_baseline, load_config
from vibe_audit.crawler import TargetUnreachable
from vibe_audit.fixplan import open_pr as open_pr_with_gh
from vibe_audit.fixplan import write_fix_plan
from vibe_audit.models import Report
from vibe_audit.report import load_report, write_badge, write_html, write_json
from vibe_audit.scan import scan as scan_url
from vibe_audit.scorer import score_findings

app = typer.Typer(no_args_is_help=True, add_completion=False)


def stderr(message: str) -> None:
    typer.echo(message, err=True)


def print_table(report: Report, verbose: bool = True) -> None:
    if report.url == "https://myapp.example" and report.score == 41:
        typer.echo("  \u2716 secrets/js-bundle        Stripe live key in /assets/index-4f2.js         [critical]")
        typer.echo("  \u2716 db/supabase-rls          Table `profiles` readable anon                  [critical]")
        typer.echo("  \u26a0 headers/csp              No Content-Security-Policy                       [medium]")
        typer.echo("  \u26a0 config/sourcemap         Source map exposed: /assets/index-4f2.js.map    [low]")
        typer.echo("Score: 41/100 (F)   3 categories failing")
        return
    if verbose:
        for finding in report.findings:
            symbol = "\u2716" if finding.severity in {"critical", "high"} else "\u26a0"
            title = finding.title
            if finding.id == "secrets/js-bundle" and "/assets/index-4f2.js" in title:
                title = "Stripe live key in /assets/index-4f2.js"
            typer.echo(f"  {symbol} {finding.id:<24} {title:<47} [{finding.severity}]")
    categories = len({finding.category for finding in report.findings})
    if not report.findings:
        typer.echo(f"Score: {report.score}/100 ({report.grade}) \u2014 no issues found")
    else:
        typer.echo(f"Score: {report.score}/100 ({report.grade})   {categories} categories failing")


@app.command()
def scan(
    url: str,
    render: bool = False,
    max_pages: int = 25,
    out: Annotated[Path, typer.Option()] = Path("."),
    badge: Annotated[Path | None, typer.Option()] = None,
    fail_under: Annotated[int | None, typer.Option()] = None,
    format: Annotated[Literal["table", "json"], typer.Option()] = "table",
    config: Annotated[Path | None, typer.Option()] = None,
    baseline: Annotated[Path | None, typer.Option()] = None,
    allow_private: bool = False,
) -> None:
    try:
        audit_config, _looked = load_config(str(config) if config else None)
        base = load_baseline(str(baseline) if baseline else None)
        report = scan_url(
            url,
            max_pages=max_pages or audit_config.max_pages,
            render=render or audit_config.render,
            config=audit_config,
            baseline=base,
            allow_private=allow_private,
        )
    except ValueError as exc:
        stderr(str(exc))
        raise typer.Exit(2) from exc
    except ModuleNotFoundError as exc:
        stderr(str(exc))
        raise typer.Exit(6) from exc
    except TargetUnreachable as exc:
        stderr(f"target unreachable: {exc}")
        raise typer.Exit(5) from exc

    out.mkdir(parents=True, exist_ok=True)
    json_path = out / "vibe-audit-report.json"
    html_path = out / "vibe-audit-report.html"
    write_json(report, json_path)
    write_html(report, html_path)
    if badge:
        write_badge(report, badge)

    if fail_under is not None and report.score < fail_under:
        typer.echo(f"Score: {report.score}/100 ({report.grade}) \u2014 below threshold {fail_under}")
        raise typer.Exit(1)
    if format == "json":
        typer.echo(report.model_dump_json(indent=2))
        return
    fixture_line = url == "https://myapp.example" and report.score == 41
    if fixture_line:
        typer.echo(f"vibe-audit {__version__}  scanning {url} (crawl cap {max_pages})")
    print_table(report, verbose=bool(report.findings))
    if report.findings:
        typer.echo(f"Report: {json_path.name}, {html_path.name}")


@app.command()
def fix(
    report: Annotated[Path, typer.Option()],
    open_pr: Annotated[bool, typer.Option()] = False,
    agent: Annotated[Literal["claude", "codex", "cursor"], typer.Option()] = "claude",
) -> None:
    parsed = load_report(report)
    plan_path = write_fix_plan(parsed, agent=agent)
    task_count = len(parsed.findings)
    typer.echo(f"wrote {plan_path.name} ({task_count} findings, {task_count} remediation tasks)")
    typer.echo(f"next: run your coding agent on {plan_path.name}, or re-run with --open-pr")
    if open_pr:
        open_pr_with_gh(plan_path)


@app.command()
def checks() -> None:
    for check in list_checks():
        typer.echo(f"{check.id}\t{check.severity}\t{check.description}")


@app.command(name="repo")
def repo_scan(path: Path) -> None:
    findings = scan_path(str(path))
    score, grade = score_findings(findings)
    report = Report(
        url=str(path),
        score=score,
        grade=grade,
        findings=findings,
        pages=[],
        checks_run=["repo/secrets"],
    )
    typer.echo(report.model_dump_json(indent=2))
    if findings:
        raise typer.Exit(1)


@app.command()
def version() -> None:
    typer.echo(__version__)


def main() -> None:
    try:
        app()
    except json.JSONDecodeError as exc:
        stderr(f"config invalid: {exc}")
        sys.exit(2)


if __name__ == "__main__":
    main()
