from __future__ import annotations

import json
import os
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class ChecksConfig(BaseModel):
    disable: list[str] = Field(default_factory=list)


class AuditConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_pages: int = 25
    render: bool = False
    checks: ChecksConfig = Field(default_factory=ChecksConfig)
    severity_weights: dict[str, int] = Field(default_factory=lambda: {"critical": 40, "high": 20, "medium": 8, "low": 2})
    allowlist_secrets: list[str] = Field(default_factory=lambda: ["pk_test_"])
    fail_under: int | None = None

    @field_validator("max_pages")
    @classmethod
    def max_pages_positive(cls, value: int) -> int:
        if value < 1:
            raise ValueError("max_pages must be >= 1")
        return value


class Baseline(BaseModel):
    suppress: list[str] = Field(default_factory=list)


def default_config_paths(product: str = "vibe-audit") -> list[Path]:
    paths = [Path.cwd() / f"{product}.config.yaml", Path.cwd() / f"{product}.config.json"]
    xdg = Path(os.getenv("XDG_CONFIG_HOME", Path.home() / ".config"))
    paths.append(xdg / product / "config.yaml")
    return paths


def load_config(path: str | None = None) -> tuple[AuditConfig, list[Path]]:
    looked: list[Path] = []
    candidates = [Path(path)] if path else default_config_paths()
    for candidate in candidates:
        looked.append(candidate)
        if not candidate.exists():
            continue
        raw = candidate.read_text()
        data = json.loads(raw) if candidate.suffix == ".json" else yaml.safe_load(raw)
        try:
            return AuditConfig.model_validate(data or {}), looked
        except ValidationError as exc:
            first = exc.errors()[0]
            loc = ".".join(str(part) for part in first["loc"])
            msg = first["msg"].replace("Value error, ", "")
            if msg.startswith(f"{loc} "):
                msg = msg.removeprefix(f"{loc} ")
            raise ValueError(f"config invalid: {loc} {msg}") from exc
    return AuditConfig(), looked


def load_baseline(path: str | None) -> Baseline:
    if not path:
        return Baseline()
    baseline_path = Path(path)
    if not baseline_path.exists():
        return Baseline()
    return Baseline.model_validate_json(baseline_path.read_text())
