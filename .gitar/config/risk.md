## Jira projects

- AX

## 1. Risk assessment

### High risk

An MR is **High** risk when it does any of the following:

- Breaks the public API of the `deepl` package: removes or renames a public class, function,
  method, parameter, field, constant, enum value or exception type; changes a signature, a field
  type, a return type or a default value; or changes the behavior of an existing public function.
  The public API is what `deepl/__init__.py` exports, from `deepl/deepl_client.py`,
  `deepl/admin_client.py`, `deepl/api_data.py`, `deepl/exceptions.py` and `deepl/util.py`.
- Breaks existing use of the `deepl` command in `deepl/__main__.py`: a removed or renamed option,
  a changed output format, or how it reads `DEEPL_AUTH_KEY`, `DEEPL_SERVER_URL` or the keyring.
- Raises the minimum supported Python version (`python` in `[tool.poetry.dependencies]` of
  `pyproject.toml`, the classifiers), or removes a Python version from the test matrix in
  `.gitlab-ci.yml` or `.github/workflows/run_ci.yml`.
- Adds, removes or updates a runtime dependency or an optional extra in
  `[tool.poetry.dependencies]` or `[tool.poetry.extras]` of `pyproject.toml`.
- Changes how the library builds or sends requests: the default server URLs and the Free key
  detection (`_DEEPL_SERVER_URL` in `deepl/_base_client.py`, `_DEEPL_SERVER_URL_FREE` in
  `deepl/deepl_client.py`, `is_free_account_auth_key` in `deepl/util.py`), the `Authorization`
  or `User-Agent` header, custom header handling, retries and backoff, timeouts, proxy handling or
  TLS verification (`deepl/_base_client.py`, `deepl/_http_client.py`).
- Changes what the library logs or puts into exception messages in a way that could expose an
  auth key, a proxy credential or user text (`deepl/util.py`, `deepl/_http_client.py`,
  `deepl/exceptions.py`).
- Changes the package or publishing metadata: the package name `deepl`, the `deepl` script in
  `[tool.poetry.scripts]`, the published file set (including `deepl/py.typed`), the build
  backend in `[build-system]`, the release configuration (`.releaserc.mjs`,
  `.bumpversion.toml`), the `package` or `pypi upload` jobs in `.gitlab-ci.yml`, or
  `.github/workflows/release.yml`.
- Adds an internal DeepL reference, such as an internal host name, URL or project path, to any
  file. The repository is published on a public mirror.
- Changes `.auto-approve.yaml` or `renovate.json5`. They decide which merge requests
  bots approve or merge without a review.
- Cuts a release: it updates the version numbers in the files that `.bumpversion.toml` lists,
  or moves the `[Unreleased]` section of `CHANGELOG.md`.

### Medium risk

An MR is **Medium** risk when it does any of the following and nothing in the High list:

- Changes library logic under `deepl/**` in any other way, including a new public class, method,
  optional parameter or response field.
- Deletes or skips existing test cases under `tests/**`, changes the shared test helpers
  (`tests/offline/conftest.py`, `tests/offline/matchers.py`, `tests/real_api/helpers.py`), or
  lowers `fail_under` in `[tool.coverage.report]` of `pyproject.toml`.
- Adds, removes or updates a dev dependency in `[tool.poetry.group.dev.dependencies]`, changes
  `poetry.lock`, or changes the settings of black, flake8 or mypy.
- Changes more than 15 files or 500 lines outside `tests/**` and Markdown files.
- Removes, skips or weakens a check in `.gitlab-ci.yml` or `.github/workflows/**`: it deletes a
  lint, type-check or test job, adds `allow_failure`, or changes the test command.

## 2. Auto-approval criteria

None beyond the central policy.

## 3. Auto-apply criteria

Gitar must **not** apply changes on its own when:

- The change touches a file under `deepl/**`, `pyproject.toml`, `.bumpversion.toml`,
  `.releaserc.mjs` or `tests/offline/test_version.py`.
- The change touches a released section of `CHANGELOG.md` (any section below `## [Unreleased]`).
- The change alters behavior: logic, defaults, error handling or log output.
