"""Fill missing Zensical settings without replacing repository content."""

from collections.abc import MutableMapping
from pathlib import Path
import tomllib
from typing import Any

import tomlkit
from tomlkit.exceptions import TOMLKitError
from tomlkit.items import AoT, Table

_POLICY = tomllib.loads(Path(__file__).with_suffix(".toml").read_text(encoding="utf-8"))


def _opening_comments(text: str) -> str:
    """Read only the comments and blank lines before the first TOML statement."""
    end = 0
    for line in text.splitlines(keepends=True):
        if line.strip() and not line.lstrip().startswith("#"):
            break
        end += len(line)
    return text[:end]


def _add_default(current: MutableMapping[str, Any], key: str, value: Any) -> None:
    """Keep section headings attached to the following table."""
    if isinstance(current, Table) and not isinstance(value, (Table, AoT)):
        body = current.value.body
        end = next(
            (i for i, (_, item) in enumerate(body) if isinstance(item, (Table, AoT))),
            len(body),
        )
        index = end
        while index and body[index - 1][0] is None:
            index -= 1
        if index < end:
            # WHY: Normal assignment appends after the next section's comments.
            current.value._insert_at(index, key, value)
            return
    current[key] = value


def _fill_missing(
    current: MutableMapping[str, Any], defaults: MutableMapping[str, Any]
) -> None:
    """Descend through tables only, keeping arrays and their order intact."""
    for key, value in defaults.items():
        if key not in current:
            _add_default(current, key, value)
        elif isinstance(current[key], MutableMapping) and isinstance(
            value, MutableMapping
        ):
            _fill_missing(current[key], value)


def merge_zensical_configuration(
    existing_text: str | None,
    rendered_text: str,
) -> str:
    """Apply missing defaults to the saved document or validate a new file.

    Raises:
        ValueError: If the inputs or combined document cannot be interpreted safely.
    """
    source = "rendered template"
    try:
        defaults = tomlkit.parse(rendered_text)
        template = tomllib.loads(rendered_text)
        if not isinstance(template.get("project", {}), dict):
            raise TypeError("Expected a [project] table.")
        if existing_text is None:
            return rendered_text

        source = "repository file"
        expected = tomllib.loads(existing_text)
        if _POLICY["refresh_header"]:
            header = _opening_comments(rendered_text)
            if header.strip():
                body = existing_text.removeprefix(_opening_comments(existing_text))
                existing_text = header + ("" if header.endswith("\n") else "\n") + body
        current = tomlkit.parse(existing_text)
        if not isinstance(expected.get("project", {}), dict):
            raise TypeError("Expected a [project] table.")

        project = defaults.get("project", {})
        for key in _POLICY["project"]["preserve_absence"]:
            project.pop(key, None)
            template.get("project", {}).pop(key, None)

        # WHY: Check the serialized result independently for misplaced or lost keys.
        _fill_missing(expected, template)
        if expected == current.unwrap():
            return existing_text
        source = "merged configuration"
        _fill_missing(current, defaults)
        result = current.as_string()
        if tomllib.loads(result) != expected:
            raise ValueError(
                "Merged settings did not match the expected TOML structure."
            )
    except (TOMLKitError, ValueError, TypeError) as exc:
        raise ValueError(f"{source}: {exc}") from exc
    return result
