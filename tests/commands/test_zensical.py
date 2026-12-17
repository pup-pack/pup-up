"""Exercise Zensical synchronization against saved working files."""

from pathlib import Path
import tomllib

import pytest

from pup_up.commands import update

_TEMPLATE = """[project]
site_name = "Docs"
site_description = "Project Documentation"
site_url = "default"
repo_name = "default"
repo_url = "default"
nav = ["default.md"]
extra_css = ["default.css"]
extra_javascript = ["default.js"]
docs_dir = "docs"

[project.theme]
language = "en"
features = ["default"]

[project.plugins.search]
lang = "en"
"""


@pytest.fixture
def config(tmp_path: Path) -> Path:
    """Create an unstaged Python repository and a local template layer."""
    repo = tmp_path / "example"
    repo.mkdir()
    (repo / ".git").mkdir()
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "example"\n', encoding="utf-8"
    )
    templates = tmp_path / "templates"
    (templates / "ALL").mkdir(parents=True)
    (templates / "ALL" / ".editorconfig").write_text("root = true\n", encoding="utf-8")
    layer = templates / "ALL-PY"
    layer.mkdir()
    (layer / "zensical.toml.template").write_text(_TEMPLATE, encoding="utf-8")
    return repo / "zensical.toml"


def _sync(config: Path, *, write: bool = False) -> None:
    """Select only the local Zensical configuration."""
    assert (
        update.run(
            root=config.parent,
            templates_path=config.parents[1] / "templates",
            selected_paths=[Path(config.name)],
            show_diff=True,
            write=write,
        )
        == 0
    )
    assert not (config.parent / ".editorconfig").exists()


def test_saved_customizations(config: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Keep local settings and comments when navigation precedes other sections."""
    original = """# === SITE ===
[project]
site_name = "Course" # CUSTOM: Browser tab
site_description = "Labs"
site_url = "local"
repo_name = "course"
repo_url = "source"
nav = [
    { Home = "index.md" },
]
extra_css = ["course.css"]
extra_javascript = [{ path = "first.js", type = "module" }, "second.js"]

[project.extra.analytics]
provider = "custom"
property = "local-id"

[project.markdown_extensions]
admonition = {}

[project.plugins.quiz]
enabled = true

[project.theme]
features = ["local"]

# === APPEARANCE ===
[[project.theme.palette]]
scheme = "slate"

[custom]
unknown = 42
"""
    config.write_text(original, encoding="utf-8")
    _sync(config)
    preview = capsys.readouterr().out
    assert "WOULD CHANGE" in preview
    assert '+docs_dir = "docs"' in preview
    assert config.read_text(encoding="utf-8") == original

    # WHY: A saved change between preview and write must win without staging.
    saved = original.replace("Labs", "Updated labs")
    config.write_text(saved, encoding="utf-8")
    _sync(config, write=True)
    result = config.read_text(encoding="utf-8")
    expected = tomllib.loads(saved)
    project = expected["project"]
    project["docs_dir"] = "docs"
    project["theme"]["language"] = "en"
    project["plugins"]["search"] = {"lang": "en"}
    assert tomllib.loads(result) == expected
    assert result.startswith("# === SITE ===")
    assert "# CUSTOM: Browser tab" in result
    assert "# === APPEARANCE ===\n[[project.theme.palette]]" in result

    capsys.readouterr()
    _sync(config, write=True)
    assert "CURRENT" in capsys.readouterr().out
    assert config.read_text(encoding="utf-8") == result


@pytest.mark.parametrize("old_header", ["", "# Old instructions\n# More notes\n\n"])
def test_header_only_update(
    config: Path, old_header: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Propagate documentation changes even when no settings need updating."""
    template = config.parents[1] / "templates" / "ALL-PY" / "zensical.toml.template"
    header = "# === STANDARD ===\n# WHAT: Build the site.\n\n# HOW: Preview it.\n\n"
    template.write_text(header + _TEMPLATE, encoding="utf-8")
    body = _TEMPLATE.replace('site_name = "Docs"', '# Local note\nsite_name = "Course"')
    config.write_text(old_header + body, encoding="utf-8")

    _sync(config)
    assert "+# HOW: Preview it." in capsys.readouterr().out
    assert config.read_text(encoding="utf-8") == old_header + body

    _sync(config, write=True)
    result = config.read_text(encoding="utf-8")
    assert result == header + body
    assert tomllib.loads(result) == tomllib.loads(body)
    capsys.readouterr()
    _sync(config, write=True)
    assert "CURRENT" in capsys.readouterr().out
    assert config.read_text(encoding="utf-8") == result


def test_automatic_navigation(config: Path) -> None:
    """Supply missing metadata while leaving navigation automatic."""
    config.write_text("[project]\n", encoding="utf-8")
    _sync(config, write=True)
    expected = tomllib.loads(_TEMPLATE)
    del expected["project"]["nav"]
    assert tomllib.loads(config.read_text(encoding="utf-8")) == expected


@pytest.mark.parametrize("content", [b"[project]\nnav = [", b"project = 1", b"\xff"])
def test_unsafe_configuration(
    config: Path, content: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    """Protect unreadable or invalid input even in write mode."""
    config.write_bytes(content)
    _sync(config, write=True)
    output = capsys.readouterr().out
    assert "PROTECTED" in output
    assert "Skipping zensical.toml" in output
    assert config.read_bytes() == content


def test_invalid_template(config: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Avoid creating an invalid file from a broken template."""
    template = config.parents[1] / "templates" / "ALL-PY" / "zensical.toml.template"
    template.write_text("[project", encoding="utf-8")
    _sync(config, write=True)
    assert "PROTECTED" in capsys.readouterr().out
    assert not config.exists()
