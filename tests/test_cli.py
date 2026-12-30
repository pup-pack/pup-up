"""tests/test_cli.py.

Tests for cli.py - argument parsing and dispatch.
"""

from pathlib import Path

import pytest

from pup_up.cli import build_parser, main


def test_build_parser_returns_parser() -> None:
    parser = build_parser()
    assert parser is not None


def test_version_is_reported(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])

    assert excinfo.value.code == 0
    assert capsys.readouterr().out.startswith("pup-up ")


def test_missing_root_reports_one_clear_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "does-not-exist"

    assert main(["--root", str(missing)]) == 1

    error = capsys.readouterr().err
    assert error.startswith("[pup-up] ERROR: ")
    assert str(missing) in error
    assert "Traceback" not in error
