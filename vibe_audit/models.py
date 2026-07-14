from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low"]


class Finding(BaseModel):
    id: str
    category: str
    severity: Severity
    title: str
    evidence: str
    url: str
    remediation: str


class Page(BaseModel):
    url: str
    status_code: int
    content_type: str = ""


class CheckInfo(BaseModel):
    id: str
    severity: Severity
    description: str


class Report(BaseModel):
    schema_version: str = "1.0"
    url: str
    scanned_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    score: int
    grade: str
    findings: list[Finding]
    pages: list[Page]
    checks_run: list[str]
    partial: bool = False
    notes: list[str] = Field(default_factory=list)

    def to_html(self, path: str) -> None:
        from vibe_audit.report import write_html

        write_html(self, path)

    def badge_svg(self, path: str) -> None:
        from vibe_audit.report import write_badge

        write_badge(self, path)
