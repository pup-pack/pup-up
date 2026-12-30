# Changelog

<!-- markdownlint-disable MD013 (long line) -->
<!-- markdownlint-disable MD024 (repeated sections) -->

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

---

## [Unreleased]

### Changed

- Updated `sit.ps1` and `sit.sh` to stop on type errors.

---

## [0.8.0] - 2026-12-30

### Added

- `--version` option.

### Fixed

- Report mistakes such as a wrong `--root`, `--ref`, or file name in one clear line
  instead of a traceback.

---

## [0.7.0] - 2026-12-24

### Added

- Update files in the `ALL-IF-PRESENT` template folder only when the repository
  already has them, and never add them.
- Offer the `ALL-LEAN` template layer to SE Lean repositories.

---

## [0.6.0] - 2026-12-23

### Changed

- Do not offer the PyPI workflows when `pyproject.toml` has a
  `Private ::` classifier, such as `"Private :: Do Not Upload"`.
- Updated to pup-core v0.5.0.

---

## [0.5.0] - 2026-12-23

### Added

- Skip the basic `deploy-zensical.yml` when the repository has a special
  docs deploy, which is any `deploy-zensical-*.yml` workflow.

---

## [0.4.0] - 2026-12-23

### Changed

- Protect a managed file when `CUSTOM` appears anywhere on its file name line,
  in any letter case, such as `(ALL-REPOS-CUSTOM)`.
  The earlier `(CUSTOM)` and `+ CUSTOM` marks still work.

---

## [0.3.1] - 2026-12-18

### Fixed

- Protect managed files with explicit CUSTOM file-name headers from
  automatic replacement, preserving repository-specific settings.

---

## [0.3.0] - 2026-12-15

### Fixed

- Preserve local Zensical settings and comments when adding missing defaults.
  Navigation stays in `[project]` even when other sections follow it.
  Projects using automatic navigation keep it.

### Changed

- Updated with pup-up.
- Updated to pup-core v0.4.0.
- Refresh opening comments in `zensical.toml` from the template even when
  settings are current.
  Preserve local values and comments within the configuration.

### Removed

- Removed vestigial `templates` modules (`baseline`, `baseline_utils`,
  `fetch`, `render`) now provided by `pup-core`.
- Removed unused packaged data files `templates/data/defaults.toml`
  and `templates/data/policy.toml`.

---

## [0.2.0] - 2026-08-26

### Added

- Support for additive template layers including `ALL-PY-SRC-PYPI`.
- Protected-path handling for managed repository files.
- Stable file read and write errors for managed-file operations.
- Repository preservation policy loaded from packaged configuration.
- Zensical navigation preservation during managed template updates.

### Changed

- Updated template handling to use the shared canonical template snapshot,
  file discovery, and rendering APIs.
- Simplified `pup-up` tests to focus on command and update behavior.
- Updated default template synchronization behavior for the current
  `pup-pack/templates` repository.

---

## [0.1.4] - 2026-08-15

### Fixed

- `pup-up` now pulls current template files.
  Downloading the template archive by branch or tag name
  returned GitHub's cached tarball, which could
  lag a recent push to `pup-pack/templates` by minutes.
  The ref is now resolved to its immutable commit SHA
  and that archive is fetched, bypassing the stale
  branch cache.

### Changed

- Template snapshots are now pinned to an exact commit:
  `TemplateSnapshot.ref` records the resolved 40-character SHA
  rather than the requested branch/tag,
  making each run reproducible and the applied template commit inspectable.
- Ref resolution adds one `api.github.com` request per run.
  `GITHUB_TOKEN` / `GH_TOKEN` are honored for a higher rate limit;
  a full SHA passed as the ref skips resolution entirely.

---

## [0.1.3] - 2026-08-13

- updated actions (one source of python version in project root)
- updated pyproject.toml
- deleted pyright; added ty and uv block in pyproject.toml
- improved fetch as a set
- zensical will keep existing nav
- starting on pyproject parts

---

## [0.1.1] - 2026-08-10

- updated the organization

---

## [0.1.0] - 2026-08-10

- transferred to pup-pack

---

## [0.0.5] - 2026-08-09

- Updated build section in pyproject.toml
- Updated docs/ and README

---

## [0.0.4] - 2026-08-08

### Changed

- Updated to use shared repository detection and core types from `pup-core`.
- Moved template-layer inference into `pup-up`.
- Moved template layers from repository context to the `pup-up` update plan.
- Updated update planning, filtering, and terminal reporting to preserve and report template layers.
- Updated tests for the new `pup-core` integration.

---

## [0.0.2] - 2026-08-08

### Added

- Updated to Python 3.15
- Refactored for maintainability
- Added optional repository-relative managed file selection.
- Added file-specific write support, such as `pup-up --write .gitattributes`.
- Added `--diff` mode to show unified diffs for existing managed files that would change.
- Added validation that selected paths are safe, repository-relative, and managed by `pup-up`.

### Changed

- Simplified the command-line interface to use a single update command without subparsers.
- Limited update plans, reports, diffs, and writes to selected managed files when paths are provided.

### Removed

- Removed the general `pup-up todo` command.
- Removed TODO report generation and the packaged `todo-surfaces.toml` configuration.
- Removed the unused TODO report type and related tests.

---

## [0.0.1] - 2026-08-04

### Added

- Initial `pup-up` command-line package.
- Added dry-run default command: `pup-up`.
- Added write mode: `pup-up --write`.
- Added repository detection from the current working directory.
- Added additive template layer inference.
- Added managed-file planning for canonical baseline files.
- Added GitHub raw template fetching from `pup-pack/templates`.
- Added optional local template source support.
- Added minimal repository identity token rendering.
- Added conservative write behavior for managed baseline files only.

---

## Notes on Versioning and Releases

- We use **SemVer**:
  - **MAJOR** - breaking changes
  - **MINOR** - backward-compatible additions
  - **PATCH** - fixes, documentation, tooling
- Versions are driven by git tags.
- Tag `vX.Y.Z` to release.

## Release Procedure

Follow these steps when creating a new release.

### Task 1. Update release metadata

1. Update `CITATION.cff`: change `version` and `date-released`
2. Update `CHANGELOG.md`: move from unreleased, add entry, update links
3. Update `pyproject.toml`: update `[tool.hatch.version] fallback-version`

### Task 2. Set Up & Validate

Recommended on Windows. Keep tools updated and check Markdown (requires extra tooling).

```shell
git update-git-for-windows
uv self update

$env:GITHUB_TOKEN = gh auth token
uvx pup-clean@latest
uvx pup-clean@latest --delete
npx markdownlint-cli2 --fix

# check complexity; no output is good C or below is good
uvx radon cc src -s -a -n C
uvx radon cc src -s -a
uvx radon mi src -s
```

Required. Update GitHub Actions and
pin all action references to specific vx.y.z SHAs.
Then audit the resulting GitHub configuration
for security findings.
Informational/ignored and some suppressed are fine.

```shell
$env:GITHUB_TOKEN = gh auth token
uvx pup-up@latest --write
uvx gha-tools@latest autoupdate --pin=all -s specific --write .github/workflows
uvx zizmor@latest .github/
```

Always last. Get situated for release.
If Mac/linux, use `bash sit.sh`.

```shell
./sit.ps1
uvx cffconvert --validate
uvx --with packaging validate-pyproject pyproject.toml
uvx pup-check@latest
```

Recommended. Check docs. CTRL+c to quit.

```shell
uv run python -m zensical serve
```

Required. Verify build.

```shell
uv run python -c "import shutil; from pathlib import Path; shutil.rmtree(Path('dist'), ignore_errors=True)"

uv build
uvx twine check dist/*

# run the built package
uvx --from (Get-Item dist/*.whl).FullName pup-up --version
```

### Task 3. Commit, push, tag

```shell
git add .
git commit -m "Prepare X.Y.Z"
git push -u origin main
```

Verify actions run on GitHub. After success
the following commands are the equivalent of:

```shell
# git tag vX.Y.Z -m "X.Y.Z"
# git push origin vX.Y.Z
```

```shell
uvx pup-check@latest
if ($LASTEXITCODE -ne 0) { throw "Repository validation failed" }

$version = uv run --no-sync python -c "import tomllib; print(tomllib.load(open('pyproject.toml', 'rb'))['tool']['hatch']['version']['fallback-version'])"
if ($LASTEXITCODE -ne 0 -or -not $version) { throw "Cannot read project version" }

$tag = "v$version"

git tag -a $tag -m $version
if ($LASTEXITCODE -ne 0) { throw "Tag creation failed" }

git push origin $tag
```

### Task 4. Verify Publication

Verify that the GitHub Release and PyPI publication succeeded.
Confirm that PyPI serves the new version.

```shell
uvx pup-up@latest --version
```

## Release Recovery (Only As Needed)

If PyPi publication workflow fails,
check the workflow logs and service status:

- <https://www.githubstatus.com/>
- <https://status.python.org/>
- <https://status.sigstore.dev/>

Check whether the GitHub Release and PyPI distributions already exist
before retrying.

Re-run failed jobs from the GitHub Actions tab.
If the rerun option is unavailable, use the GitHub CLI.
Select the appropriate failed release run when prompted.

```shell
gh run list --workflow release-pypi.yml --limit 5
gh run rerun --failed
```

Preserve existing version tags when retrying publication.

## Delete an Incorrect Tag (Only As Needed)

Use only to correct an erroneous tag, not to retry a failed workflow.
Do not reuse versions already published to PyPI or archived by Zenodo.

```shell
git tag -d vX.Y.Z
git push origin :refs/tags/vX.Y.Z
```

## Links

[Unreleased]: https://github.com/pup-pack/pup-up/compare/v0.8.0...HEAD
[0.8.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.8.0
[0.7.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.7.0
[0.6.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.6.0
[0.5.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.5.0
[0.4.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.4.0
[0.3.1]: https://github.com/pup-pack/pup-up/releases/tag/v0.3.1
[0.3.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.3.0
[0.2.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.2.0
[0.1.4]: https://github.com/pup-pack/pup-up/releases/tag/v0.1.4
[0.1.3]: https://github.com/pup-pack/pup-up/releases/tag/v0.1.3
[0.1.1]: https://github.com/pup-pack/pup-up/releases/tag/v0.1.1
[0.1.0]: https://github.com/pup-pack/pup-up/releases/tag/v0.1.0
[0.0.5]: https://github.com/pup-pack/pup-up/releases/tag/v0.0.5
[0.0.4]: https://github.com/pup-pack/pup-up/releases/tag/v0.0.4
[0.0.2]: https://github.com/pup-pack/pup-up/releases/tag/v0.0.2
[0.0.1]: https://github.com/pup-pack/pup-up/releases/tag/v0.0.1

<!-- markdownlint-enable MD013 (long line) -->
<!-- markdownlint-enable MD024 (repeated sections) --> -->
