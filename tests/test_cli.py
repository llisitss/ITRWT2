import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_it_exits_with_code_one_when_argument_is_missing() -> None:
    result = subprocess.run(
        [sys.executable, "cli.py"],
        check=False,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    assert "No such argument: username" in result.stdout
