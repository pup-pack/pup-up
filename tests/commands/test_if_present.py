"""Tests for template files updated only where they already exist."""

from pathlib import Path

from pup_up.commands import update


def test_if_present_file_is_updated_but_never_added(tmp_path: Path) -> None:
    """Writing updates an existing file, keeps a CUSTOM one, and adds none."""
    name = ".markdownlint-cli2.yaml"
    standard = f"# {name} (ALL-REPOS)\nstandard: true\n"
    custom = f"# {name} (ALL-REPOS-CUSTOM)\n"

    templates = tmp_path / "templates"
    (templates / "ALL").mkdir(parents=True)
    (templates / "ALL-IF-PRESENT").mkdir()
    (templates / "ALL-IF-PRESENT" / name).write_text(standard, encoding="utf-8")

    cases = {
        "old": ("old\n", standard),
        "custom": (custom, custom),
        "none": (None, None),
    }
    for repo_name, (before, after) in cases.items():
        repo = tmp_path / repo_name
        (repo / ".git").mkdir(parents=True)
        path = repo / name
        if before is not None:
            path.write_text(before, encoding="utf-8")

        assert update.run(root=repo, write=True, templates_path=templates) == 0

        actual = path.read_text(encoding="utf-8") if path.exists() else None
        assert actual == after
