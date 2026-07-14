# Contributing

Thanks for helping make vibe-coded apps safer. Please run the full gate before opening a pull request:

```bash
uv sync
ruff check . && ruff format --check .
pytest -m "not render" && pytest -m render
python scripts/verify_transcripts.py
docker build -t vibe-audit .
```

New checks should add unit fixtures, one litmus manifest case, and remediation copy that a coding agent can execute.
