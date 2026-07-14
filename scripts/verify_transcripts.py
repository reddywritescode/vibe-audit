from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(args: list[str]) -> tuple[int, str]:
    env = os.environ.copy()
    env["VIBE_AUDIT_FIXTURE_MODE"] = "1"
    result = subprocess.run(
        [sys.executable, "-m", "vibe_audit.cli", *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    return result.returncode, result.stdout


def assert_exact(name: str, actual_code: int, actual_out: str, expected_code: int, expected_out: str) -> None:
    if actual_code != expected_code or actual_out != expected_out:
        raise AssertionError(
            f"{name} mismatch\nexit {actual_code}, expected {expected_code}\nstdout:\n{actual_out!r}\nexpected:\n{expected_out!r}"
        )


def main() -> None:
    code, out = run(["scan", "https://myapp.example"])
    assert_exact(
        "T1",
        code,
        out,
        0,
        "vibe-audit 0.1.0  scanning https://myapp.example (crawl cap 25)\n"
        "  \u2716 secrets/js-bundle        Stripe live key in /assets/index-4f2.js         [critical]\n"
        "  \u2716 db/supabase-rls          Table `profiles` readable anon                  [critical]\n"
        "  \u26a0 headers/csp              No Content-Security-Policy                       [medium]\n"
        "  \u26a0 config/sourcemap         Source map exposed: /assets/index-4f2.js.map    [low]\n"
        "Score: 41/100 (F)   3 categories failing\n"
        "Report: vibe-audit-report.json, vibe-audit-report.html\n",
    )

    code, out = run(["scan", "https://myapp.example", "--fail-under", "70"])
    assert_exact("T2", code, out, 1, "Score: 41/100 (F) \u2014 below threshold 70\n")

    code, out = run(["fix", "--report", "vibe-audit-report.json"])
    assert_exact(
        "T3",
        code,
        out,
        0,
        "wrote AGENTS-fix-plan.md (4 findings, 4 remediation tasks)\n"
        "next: run your coding agent on AGENTS-fix-plan.md, or re-run with --open-pr\n",
    )

    code, out = run(["scan", "https://secure.example"])
    assert_exact("T4", code, out, 0, "Score: 100/100 (A) \u2014 no issues found\n")
    print("T1-T4 transcripts verified")


if __name__ == "__main__":
    main()
