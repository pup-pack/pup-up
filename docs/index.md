# pup-up

<img src="images/pup.png" alt="pup-pack logo" width="110">

`pup-up` brings a Python repository up to a managed professional baseline.

It is designed for repositories that follow repeatable professional patterns
but still contain local, project-specific work.
The tool updates shared repository infrastructure from canonical templates
while preserving source code, tests, notebooks, data, documentation,
and other project-specific surfaces unless those areas are explicitly managed.

## Purpose

Many professional Python repositories share the same infrastructure:

- editor and Git configuration
- ignore and line-ending rules
- Markdown, YAML, and link-checking configuration
- Python tooling configuration
- documentation tooling configuration
- continuous integration workflows
- release and package validation surfaces

Keeping those files synchronized by hand is error-prone.
`pup-up` makes the shared parts explicit, repeatable, and reviewable.

## Design Model

`pup-up` separates repository maintenance into three concerns:

1. **Canonical templates** define the standard files and managed content.
2. **Repository conventions** identify the target repository shape and applicable template layers.
3. **Repository-specific surfaces** remain local to the project and require human review.

The tool is intentionally conservative.
It updates files that are known to be managed and reports
the areas that require human judgment.

## Template Layers

Templates are applied as ordered layers.
Later layers may override files from earlier layers.

The standard layer model increases in specificity:

- `ALL` for files shared by all repositories.
- `ALL-PY` for Python repository tooling.
- `ALL-PY-SRC` for Python repositories with a `src/` package layout.
- `ALL-PY-SRC-PYPI` for publishable Python `src/` package repositories.
- `ALL-LEAN` for SE Lean repositories, which have `lakefile.toml`,
  `lean-toolchain`, `SE_MANIFEST.toml`, `SE/`, and `SETest/`.

Layers are additive across managed files while allowing a more specific
layer to supersede an earlier version of the same file.

To keep a repository from being treated as publishable,
add `"Private :: Do Not Upload"` to `classifiers` in `pyproject.toml`.
It keeps the other Python layers but not `ALL-PY-SRC-PYPI`.
PyPI also refuses uploads that have this classifier.
Delete the line to publish the package.

Files in `ALL-IF-PRESENT` are updated in any repository that already has them.
They are never added.

## Managed and Preserved Surfaces

A managed surface is a file that can be updated from the canonical baseline.

A preserved surface is project-specific and
should not be overwritten automatically.
Examples include source code, tests, notebooks, data files,
SQL files, and project-specific documentation.

To protect a managed file, add `CUSTOM` to its file name line,
which must be in the first ten lines.
For example, `# prek.toml (ALL-PY-SRC-REPOS-CUSTOM)`.
`CUSTOM` may appear anywhere on that line, in any letter case.
The file is reported as protected and is not overwritten,
even when explicitly selected with `--write`.
`CUSTOM:` comments on other lines do not protect a file.

### Docs Deploy Workflows

A special docs deploy supersedes the basic one.
When `.github/workflows/` contains any `deploy-zensical-*.yml`,
such as `deploy-zensical-lean.yml`, the basic `deploy-zensical.yml`
is reported as protected and is not added or updated.
An existing basic file is not removed.

### Zensical Configuration

A new `zensical.toml` receives the rendered template.
For an existing file, `pup-up` fills missing settings within each table.
Existing values take precedence, including site metadata, analytics,
theme options, and complete arrays such as ordered JavaScript modules.
Changing a template default leaves an existing value unchanged.

When `refresh_header` is enabled, opening comments from the template
replace the comments and blank lines before the first TOML statement.
Keep repository-specific notes beside the settings they explain.
A template without opening comments leaves the local header intact.

The policy in `src/pup_up/templates/zensical.toml` lists project keys
whose absence has meaning.
For example, omitting `nav` lets Zensical discover pages automatically.
If the TOML cannot be read or merged safely, the plan marks the file
as protected and reports the reason.

## See Also

- [API Reference](./api.md)
- [Source Repository](https://github.com/pup-pack/pup-up)
- [PyPI Package](https://pypi.org/project/pup-up/)
- [Contributing](https://github.com/pup-pack/pup-up/blob/main/CONTRIBUTING.md)
- [Changelog](https://github.com/pup-pack/pup-up/blob/main/CHANGELOG.md)

## PUP Pack

This command-line tool is part of the
[Professional Upkeep of Projects (PUP) tools](https://github.com/pup-pack).
