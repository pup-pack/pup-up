"""Tests for the update command."""

from pathlib import Path

import pytest
from pytest import CaptureFixture

from pup_up.commands import update


def test_update_command_dry_run_with_local_templates(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """The update command should plan managed files without writing in dry-run mode."""
    repo = tmp_path / "example-python-repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    (repo / "src").mkdir()
    (repo / "pyproject.toml").write_text(
        """
[project]
name = "example-python-repo"
version = "0.1.0"
""".strip()
        + "\n",
        encoding="utf-8",
    )

    templates = tmp_path / "templates"
    (templates / "ALL").mkdir(parents=True)
    (templates / "ALL-PY").mkdir(parents=True)
    (templates / "ALL-PY-SRC").mkdir(parents=True)

    (templates / "ALL" / ".editorconfig").write_text(
        "root = true\n",
        encoding="utf-8",
    )
    (templates / "ALL-PY" / ".pre-commit-config.yaml").write_text(
        "repos: []\n",
        encoding="utf-8",
    )
    (templates / "ALL-PY" / "zensical.toml.template").write_text(
        'repo = "{{github_handle}}/{{ repo_name }}"\nsite = "{{ site_url }}"\n',
        encoding="utf-8",
    )

    exit_code = update.run(
        root=repo,
        write=False,
        templates="pup-pack/templates",
        ref="main",
        templates_path=templates,
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "[pup-up] DRY RUN" in captured.out
    assert "[pup-up] repo: example-python-repo" in captured.out
    assert "[pup-up] layers: ALL -> ALL-PY -> ALL-PY-SRC" in captured.out
    assert "WOULD ADD     .editorconfig [ALL]" in captured.out
    assert "WOULD ADD     .pre-commit-config.yaml [ALL-PY]" in captured.out
    assert "WOULD ADD     zensical.toml [ALL-PY]" in captured.out

    assert not (repo / ".editorconfig").exists()
    assert not (repo / ".pre-commit-config.yaml").exists()
    assert not (repo / "zensical.toml").exists()


def test_update_command_layer_override_uses_later_layer(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Later additive layers should override earlier managed files."""
    repo = tmp_path / "example-python-repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    (repo / "pyproject.toml").write_text(
        """
[project]
name = "example-python-repo"
version = "0.1.0"
""".strip()
        + "\n",
        encoding="utf-8",
    )

    templates = tmp_path / "templates"
    (templates / "ALL").mkdir(parents=True)
    (templates / "ALL-PY").mkdir(parents=True)
    (templates / "ALL-PY-SRC").mkdir(parents=True)

    (templates / "ALL" / ".pre-commit-config.yaml").write_text(
        "repos: []\n",
        encoding="utf-8",
    )
    (templates / "ALL-PY" / ".pre-commit-config.yaml").write_text(
        "repos:\n  - repo: python-layer\n",
        encoding="utf-8",
    )

    exit_code = update.run(
        root=repo,
        write=True,
        templates_path=templates,
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "ADDED         .pre-commit-config.yaml [ALL-PY]" in captured.out
    assert (repo / ".pre-commit-config.yaml").read_text(encoding="utf-8") == (
        "repos:\n  - repo: python-layer\n"
    )


def test_update_command_reports_current_file(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """The update command should report current files when content already matches."""
    repo = tmp_path / "example-python-repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    (repo / "pyproject.toml").write_text(
        """
[project]
name = "example-python-repo"
version = "0.1.0"
""".strip()
        + "\n",
        encoding="utf-8",
    )
    (repo / ".editorconfig").write_text("root = true\n", encoding="utf-8")

    templates = tmp_path / "templates"
    (templates / "ALL").mkdir(parents=True)
    (templates / "ALL-PY").mkdir(parents=True)
    (templates / "ALL-PY-SRC").mkdir(parents=True)

    (templates / "ALL" / ".editorconfig").write_text(
        "root = true\n",
        encoding="utf-8",
    )

    exit_code = update.run(
        root=repo,
        write=False,
        templates_path=templates,
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "CURRENT       .editorconfig [ALL]" in captured.out


@pytest.mark.parametrize(
    ("relative_path", "header", "protected"),
    [
        (
            "prek.toml",
            "# prek.toml (ALL-PY-SRC-REPOS + CUSTOM)",
            True,
        ),
        (
            ".markdownlint.jsonc",
            "// .markdownlint.jsonc (ALL-REPOS + CUSTOM)",
            True,
        ),
        (
            "sit.ps1",
            "#Requires -Version 5.1\n\n<#\nsit.ps1 (ALL-PY-REPOS + CUSTOM)\n#>",
            True,
        ),
        ("AGENTS.md", r"# .\AGENTS.md (ALL-PY-REPOS + CUSTOM)", True),
        (
            ".github/workflows/links.yml",
            "# .github/workflows/links.yml (CUSTOM)",
            True,
        ),
        ("prek.toml", "# prek.toml (ALL-PY-SRC-REPOS-CUSTOM)", True),
        ("prek.toml", "# prek.toml (all-repos-custom)", True),
        ("prek.toml", "# prek.toml (ALL-REPOS) cUStom for this project", True),
        ("prek.toml", "# CUSTOM prek.toml", True),
        (
            ".vscode/extensions.json",
            "// SHARED STANDARD\n//\n// .vscode/extensions.json (ALL-REPOS-CUSTOM)",
            True,
        ),
        ("customers.toml", "# customers.toml (ALL-REPOS)", False),
        ("customers.toml", "# customers.toml (ALL-REPOS-CUSTOM)", True),
        ("links.yml", "# my-links.yml (CUSTOM)", False),
        ("prek.toml", "# CUSTOM: ordinary configuration note", False),
        ("prek.toml", "# .gitattributes (ALL-REPOS + CUSTOM)", False),
        (
            "prek.toml",
            "# prek.toml (ALL-PY-SRC-REPOS)\n# CUSTOM: local comment",
            False,
        ),
        (
            "prek.toml",
            "# standard header\n" * 10 + "# prek.toml (ALL-PY-SRC-REPOS + CUSTOM)",
            False,
        ),
    ],
)
def test_custom_header_protection(
    tmp_path: Path,
    capsys: CaptureFixture[str],
    relative_path: str,
    header: str,
    protected: bool,
) -> None:
    """CUSTOM on the file name line should protect a managed file."""
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    target = repo / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    current = header + "\nlocal content\n"
    target.write_text(current, encoding="utf-8")

    templates = tmp_path / "templates"
    canonical = templates / "ALL" / relative_path
    canonical.parent.mkdir(parents=True)
    desired = "standard content\n"
    canonical.write_text(desired, encoding="utf-8")

    assert update.run(root=repo, show_diff=True, templates_path=templates) == 0
    output = capsys.readouterr().out
    status = "PROTECTED" if protected else "WOULD CHANGE"
    assert f"{status:13} {relative_path} [ALL]" in output
    assert ("[pup-up] diff:" in output) is not protected
    assert target.read_text(encoding="utf-8") == current

    assert (
        update.run(
            root=repo,
            write=True,
            selected_paths=(Path(relative_path),),
            templates_path=templates,
        )
        == 0
    )
    output = capsys.readouterr().out
    status = "PROTECTED" if protected else "CHANGED"
    assert f"{status:13} {relative_path} [ALL]" in output
    assert target.read_text(encoding="utf-8") == (current if protected else desired)


@pytest.mark.parametrize(
    ("other_workflow", "superseded"),
    [
        ("deploy-zensical-lean.yml", True),
        ("deploy-zensical-ga-ai.yml", True),
        ("deploy-zensical-anything.yml", True),
        ("deploy-vue-vite.yml", False),
        ("ci-python-zensical.yml", False),
    ],
)
@pytest.mark.parametrize("basic_present", [True, False])
def test_special_deploy_supersedes_basic_deploy(
    tmp_path: Path,
    capsys: CaptureFixture[str],
    other_workflow: str,
    superseded: bool,
    basic_present: bool,
) -> None:
    """A special docs deploy should keep the basic one from being written."""
    basic = ".github/workflows/deploy-zensical.yml"
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    workflows = repo / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / other_workflow).write_text("name: other\n", encoding="utf-8")
    if basic_present:
        (repo / basic).write_text("name: old basic\n", encoding="utf-8")

    canonical = tmp_path / "templates" / "ALL" / basic
    canonical.parent.mkdir(parents=True)
    canonical.write_text("name: new basic\n", encoding="utf-8")

    assert update.run(root=repo, write=True, templates_path=tmp_path / "templates") == 0
    output = capsys.readouterr().out

    if superseded:
        assert f"PROTECTED     {basic} [ALL]" in output
        assert f"{other_workflow} supersedes it" in output
        assert (repo / basic).exists() is basic_present
        if basic_present:
            assert (repo / basic).read_text(encoding="utf-8") == "name: old basic\n"
    else:
        assert (repo / basic).read_text(encoding="utf-8") == "name: new basic\n"
