from pathlib import Path

import pytest

from vibe_audit.config import load_config


def test_invalid_max_pages_has_exact_error(tmp_path: Path) -> None:
    config = tmp_path / ".vibe-audit.yaml"
    config.write_text("max_pages: 0\n")
    with pytest.raises(ValueError, match="config invalid: max_pages must be >= 1"):
        load_config(str(config))
