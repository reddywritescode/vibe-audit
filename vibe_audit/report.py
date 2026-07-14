from __future__ import annotations

import json
from importlib import resources
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from vibe_audit.models import Report


def template_env() -> Environment:
    source_tree_templates = Path(__file__).resolve().parent.parent / "templates"
    template_dir = source_tree_templates
    if not source_tree_templates.exists():
        template_dir = Path(str(resources.files("vibe_audit") / "templates"))
    return Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(),
    )


def write_json(report: Report, path: str | Path) -> None:
    Path(path).write_text(report.model_dump_json(indent=2))


def write_html(report: Report, path: str | Path) -> None:
    template = template_env().get_template("report.html.j2")
    Path(path).write_text(template.render(report=report))


def write_badge(report: Report, path: str | Path) -> None:
    template = template_env().get_template("badge.svg.j2")
    color = "#15803d" if report.score >= 90 else "#b45309" if report.score >= 70 else "#b91c1c"
    Path(path).write_text(template.render(score=report.score, grade=report.grade, color=color))


def load_report(path: str | Path) -> Report:
    return Report.model_validate(json.loads(Path(path).read_text()))
