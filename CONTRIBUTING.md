# Contributing to nodus-store-sql

## Setup

```bash
git clone https://github.com/Masterplanner25/nodus-store-sql.git
cd nodus-store-sql
pip install -e ".[dev]"
pytest -q
```

The package lives under `src/`, so install it (editable) before running the
tests. To run them against a database other than in-memory SQLite, see "Tests" in
the README.

## Rules

- **SQLAlchemy is the only runtime dependency.** No database driver is required;
  users install their own. Async support stays behind the `[async]` extra.
- **Stay portable.** The stores use plain SQLAlchemy, not dialect-specific SQL.
  CI runs the suite on SQLite and PostgreSQL; a change that only one of them
  accepts needs a reason.
- **No migrations here.** `create_all()` is a development bootstrap. A schema change
  affects every existing database, so read [Compatibility](README.md#compatibility)
  first, and say in the CHANGELOG what an existing database needs.
- **Policy belongs to the caller.** The stores persist and claim; they don't own
  workflow, retry or scheduling decisions.

## Submitting changes

`main` is protected. Every change goes through a pull request, including the
maintainer's.

1. Fork the repo, or create a branch from `main`.
2. Add tests for any new behaviour, sync and async where both exist.
3. Add an entry under `## [Unreleased]` in `CHANGELOG.md`, in the same PR.
4. Open a pull request saying what changes and why.
5. CI (`.github/workflows/ci.yml`) runs two jobs:
   - **`test`**:
     - pytest on Python 3.11, 3.12 and 3.13 (SQLite);
     - pytest against SQLAlchemy 2.0.0, the oldest release allowed;
     - builds the wheel and sdist and checks them with `twine check`;
     - installs the wheel and runs the README examples (`.github/wheel_smoke.py`).
   - **`postgres`**: the same suite against PostgreSQL 16, sync and async.

   The PR can merge only when `test` passes and the branch is up to date with
   `main`. Use "Update branch" on the PR if it falls behind. `postgres` isn't
   required, but a failure there means the store isn't portable.

## Security

See [SECURITY.md](SECURITY.md). Report vulnerabilities privately, not as issues.
