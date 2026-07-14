import json
from pathlib import Path


def test_litmus_manifest_has_thirty_cases() -> None:
    manifest = Path("examples/litmus/manifest.json")
    cases = json.loads(manifest.read_text())["cases"]
    assert len(cases) == 30
    categories = {case["category"] for case in cases}
    assert {"secrets", "rls", "headers", "cors", "sourcemap", "redirect", "error-leak", "clean"} <= categories
