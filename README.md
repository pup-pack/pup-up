# pup-up: Professional Python Project Updater

[![PyPI](https://img.shields.io/pypi/v/pup-up?logo=pypi&label=pypi)](https://pypi.org/project/pup-up/)
[![Docs Site](https://img.shields.io/badge/docs-site-blue?logo=github)](https://pup-pack.github.io/pup-up/)
[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/pup-pack/pup-up)
[![Python 3.15](https://img.shields.io/badge/python-3.15%2B-blue?logo=python)](https://github.com/pup-pack/pup-up/blob/main/pyproject.toml)
[![uv managed](https://img.shields.io/badge/uv-managed-DE5FE9)](https://docs.astral.sh/uv/)
[![ty type checked](https://img.shields.io/badge/ty-type_checked-2F80ED)](https://docs.astral.sh/ty/)
[![Zensical docs](https://img.shields.io/badge/Zensical-docs-purple)](https://zensical.org/)
[![MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](https://github.com/pup-pack/pup-up/blob/main/LICENSE)

[![CI](https://github.com/pup-pack/pup-up/actions/workflows/ci-python-zensical.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-up/actions/workflows/ci-python-zensical.yml)
[![Docs-Deploy](https://github.com/pup-pack/pup-up/actions/workflows/deploy-zensical.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-up/actions/workflows/deploy-zensical.yml)
[![Pre-Release](https://github.com/pup-pack/pup-up/actions/workflows/pre-release.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-up/actions/workflows/pre-release.yml)
[![Release](https://github.com/pup-pack/pup-up/actions/workflows/release-pypi.yml/badge.svg)](https://github.com/pup-pack/pup-up/actions/workflows/release-pypi.yml)
[![Links](https://github.com/pup-pack/pup-up/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-up/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/pup-pack/pup-up/security)

<img
src="https://raw.githubusercontent.com/pup-pack/pup-up/main/docs/images/pup.png"
alt="pup logo"
width="110">

> Opinionated professional Python project template synchronizer

Part of the PUP Pack (Professional Upkeep of Projects).

## Purpose

Professional Python repositories commonly share infrastructure such as:

- editor and Git configuration
- ignore and line-ending rules
- Markdown, YAML, and link checking
- formatting, linting, type checking, and testing
- documentation tooling
- continuous integration
- package and release validation

`pup-up` makes it easy to keep the infrastructure files commonly used in
professional projects current and consistent.

## Benefits

`pup-up` is **pull-based**.
Each repository fetches the current baseline and applies it on its own terms.
Nothing reaches in from a central place, so:

- **Repo owner is in control.** Run it when you choose. The default is a dry run;
  nothing is written until you pass `--write`.
- **See before accept.** `--diff` shows exactly what would change,
  line by line, before any file is touched.
- **Blast radius is one repo.** A template change is applied per repository.
- **Local differences survive.** A repo that needs to diverge just doesn't
  take a specific file. Templates offer an optional baseline, never a mandate.

Templates are fetched by **immutable commit SHA**,
so an update always reflects the latest push to the template repository
and every run is pinned to an exact template commit.

Repo type is inferred from the presence of key files
so no extensive configuration is needed.
For example:

- ALL REPOS
- `pyproject.toml` indicates ALL PY REPOS
- `pyproject.toml` + `src` indicates ALL PY SRC REPOS
- `pyproject.toml` + `src` + `[build-system]` + `[tool.hatch.version]` + `[project.urls]`
  indicates ALL PY SRC PYPI REPOS

## Default Template Source

- [templates](https://github.com/pup-pack/templates)

## Update a Repo based on Templates

```shell
# see what files would change (dry run, the default)
uvx pup-up

# run the latest published version in dry-run mode
uvx pup-up@latest

# see exactly what would change, line by line
uvx pup-up --diff

# add and overwrite all the files listed (CAUTION: DESTRUCTIVE)
uvx pup-up --write

# add and overwrite only specific files listed (CAUTION: DESTRUCTIVE)
uvx pup-up --write .gitattributes .github/.yamllint.yml .github/workflows/links.yml
```

### Zensical Configuration

Preview documentation settings with `uvx pup-up --diff zensical.toml`.
For an existing file, `pup-up` adds missing template settings and keeps
saved values, comments within the configuration, and array order.
Opening comments come from the template when provided.
Omitting `nav` keeps automatic navigation enabled.
Review additions before using `--write`, especially if you deliberately
omitted a plugin or another default.

## Annotations

[.annotations/annotations.md](https://github.com/pup-pack/pup-up/blob/main/.annotations/annotations.md)

## Changelog

[CHANGELOG.md](https://github.com/pup-pack/pup-up/blob/main/CHANGELOG.md)

## Citation

[CITATION.cff](https://github.com/pup-pack/pup-up/blob/main/CITATION.cff)

## Contributing

[CONTRIBUTING.md](https://github.com/pup-pack/pup-up/blob/main/CONTRIBUTING.md)

## Documentation

[Documentation](https://pup-pack.github.io/pup-up/)

## License

[MIT](https://github.com/pup-pack/pup-up/blob/main/LICENSE)

## PUP Pack

This command-line tool is part of the
[Professional Upkeep of Projects (PUP) tools](https://github.com/pup-pack).
