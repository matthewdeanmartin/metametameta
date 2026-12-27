"""The CLI must work from a git clone with no packages installed."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run_without_packages(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    root = Path(__file__).resolve().parent.parent
    code = f"import runpy, sys; sys.path.insert(0, {str(root)!r}); runpy.run_module('metametameta', run_name='__main__')"
    # -S hides site-packages.
    return subprocess.run(
        [sys.executable, "-S", "-c", code, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=False
    )


def test_help(tmp_path: Path) -> None:
    result = run_without_packages("--help", cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert "sync-check" in result.stdout


def test_generates_from_pyproject(tmp_path: Path) -> None:
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo"\nversion = "1.2.3"\n', encoding="utf-8")
    result = run_without_packages("auto", cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert '"1.2.3"' in (tmp_path / "demo" / "__about__.py").read_text(encoding="utf-8")
