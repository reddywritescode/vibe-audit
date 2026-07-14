from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from vibe_audit.checks import list_checks
from vibe_audit.fixplan import write_fix_plan
from vibe_audit.report import load_report
from vibe_audit.scan import scan


def scan_url(args: dict[str, Any]) -> dict[str, Any]:
    report = scan(
        args["url"],
        max_pages=args.get("max_pages", 25),
        render=args.get("render", False),
    )
    return report.model_dump(mode="json")


def make_fix_plan(args: dict[str, Any]) -> dict[str, Any]:
    report = load_report(args["report"])
    path = write_fix_plan(report)
    return {"path": str(Path(path).resolve()), "tasks": len(report.findings)}


def handle(request: dict[str, Any]) -> dict[str, Any]:
    tool = request.get("tool")
    args = request.get("arguments", {})
    if tool == "scan_url":
        return scan_url(args)
    if tool == "list_checks":
        return {"checks": [check.model_dump() for check in list_checks()]}
    if tool == "make_fix_plan":
        return make_fix_plan(args)
    return {"error": f"unknown tool: {tool}"}


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        response = handle(json.loads(line))
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
