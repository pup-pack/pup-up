"""Test that managed files are always written with LF line endings."""

from pathlib import Path

import pytest

from pup_up.commands import update


def test_files_are_written_with_lf_on_every_system(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Changed and added files use LF, even on Windows.

    REQ: Do not remove this test. CRLF has come back before.
    """
    templates = tmp_path / "templates"
    (templates / "ALL").mkdir(parents=True)
    for name in (".editorconfig", ".gitattributes"):
        text = f"# {name} (ALL-REPOS)\nsecond: line\n"
        (templates / "ALL" / name).write_bytes(text.encode())

    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    (repo / ".editorconfig").write_bytes(b"old\r\n")

    # WHY: Only Windows changes LF to CRLF, so also check what was requested.
    #      Without this, the test could not fail on Linux.
    requested: list[object] = []
    original = Path.write_text

    def record(self: Path, *args: object, **kwargs: object) -> int:
        requested.append(kwargs.get("newline"))
        return original(self, *args, **kwargs)  # ty: ignore[invalid-argument-type]

    monkeypatch.setattr(Path, "write_text", record)
    assert update.run(root=repo, write=True, templates_path=templates) == 0

    assert requested == ["\n", "\n"]
    for name in (".editorconfig", ".gitattributes"):
        assert b"\r" not in (repo / name).read_bytes()
