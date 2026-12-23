# Agent Instructions

## Priorities

- **Stay within scope.** Solve only the requested problem. Preserve unrelated
  behavior, keep tests focused, and remove unnecessary changes. Fix unrelated
  issues only when they block the requested work. Never edit during read-only
  reviews or diagnoses.
- **Favor simplicity and maintainability.** Write readable, well-structured
  code. Reuse existing functionality and avoid unnecessary abstractions,
  overengineering, and speculative features.
- **Suggest follow-ups in chat.** For unrelated, non-blocking issues, propose
  separate PRs or tickets in chat. Do not implement or open them unless asked.

## Scope

This repository is the `linode.cloud` Ansible collection. Treat
[linode/cloud](.) as the collection root. The tracked
[`template/galaxy.template.yml`](template/galaxy.template.yml), `plugins/`,
`tests/`, and the Makefile define collection metadata, implementation, tests,
and local workflows. `galaxy.yml` is generated during `make build`; do not edit
it directly. Keep changes small and aligned with the existing collection
layout.

Edit tracked sources at this root. The gitignored `collections/` directory is
local install/test state, not an implementation or test target.

## Reference Docs

- Start with [README.md](README.md) for supported content, installation, usage,
  and generated module lists.
- Use [CONTRIBUTING.md](CONTRIBUTING.md) for contribution expectations and
  security reporting guidance.
- Example playbooks are under [examples](examples); end-to-end support scripts
  are under [e2e_scripts](e2e_scripts).

## Layout

- `plugins/modules/`: collection modules. CRUD modules use the base module
  pattern; read-only and list modules use the declarative
  [InfoModule](plugins/module_utils/linode_common_info.py) and
  [ListModule](plugins/module_utils/linode_common_list.py) helpers.
- `plugins/inventory/`: dynamic inventory plugin for Linode instances.
- `plugins/module_utils/`: shared bases, API helpers, specdoc helpers, and
  doc fragments. Reuse helpers here before adding new module-local plumbing.
- `tests/unit/`: pytest-style unit tests for isolated module behavior.
- `tests/integration/targets/`: `ansible-test` integration targets with task
  files and assertions.
- `scripts/` and `template/`: documentation and Galaxy metadata rendering.

## Commands

Run commands from the collection root unless noted otherwise.

- `make deps`: install runtime and development Python requirements.
- `make format`: run black, isort, and autoflake over `plugins/`.
- `make lint`: run pylint, mypy, isort check, autoflake check, and black check.
- `make test-unit`: run `ansible-test units --target-python default`.
- `PYTHONPATH=$(cd ../../.. && pwd) pytest <test-path>`: run a focused unit test
  directly while preserving collection imports.
- `make build`: install dependencies, clean artifacts, regenerate docs, render
  `galaxy.yml`, and build the collection artifact.

## Live Integration Tests

- Only run `make integration-test TEST_SUITE=<target>` with approval for live
  resources. Even a focused run updates submodules and creates an E2E firewall.
  Verify cleanup after the run, especially if setup or teardown fails.
- The [Makefile](Makefile) overwrites `tests/integration/integration_config.yml`
  with credentials (`LINODE_TOKEN` takes precedence over `LINODE_API_TOKEN`).
  If the file exists, stop unless authorized to securely preserve and restore
  it. Never print or commit it. After the run, even on failure, restore the
  original or remove only the file your run created.
- Confirm the intended `LINODE_API_URL`, `LINODE_API_VERSION`, and `LINODE_CA`
  before testing.

## Code Conventions

- Python formatting is black/isort at line length 80, not the black default 88.
- Type-checkable Python is expected in `plugins/modules` and
  `plugins/inventory`; prefer explicit, descriptive names over compact aliases.
- Use `linode_api4` and shared helpers from `plugins/module_utils` for API
  calls, pagination, filtering, update detection, and auth handling.
- Preserve module idempotency. For CRUD behavior, check existing resources,
  support check mode where the surrounding pattern does, and return `changed`
  accurately.
- Keep module names consistent with the existing triad: `resource.py`,
  `resource_info.py`, and `resource_list.py` when those behaviors exist.
- Add or adjust tests with behavior changes. Prefer targeted unit tests for
  pure logic and integration tests for API-facing idempotency, creation,
  update, and deletion flows.

## Documentation Workflow

Modules use `ansible-specdoc` metadata and doc fragments rather than only
traditional inline Ansible documentation blocks. Before changing docs, inspect
nearby modules and matching files in `plugins/module_utils/doc_fragments/`.
After changing specs, examples, or return values, check for local edits first:
`make gendocs` deletes and regenerates [docs/modules](docs/modules) and
[docs/inventory](docs/inventory) by default. Run `make gendocs`, then review
the README and both generated directories. Never hand-edit generated files.

## Collection Tooling Notes

This repo uses the Makefile targets above with black, isort, autoflake, pylint,
mypy, `ansible-test`, and `ansible-specdoc`. Follow the local tooling and file
layout unless a task explicitly asks to change them.
