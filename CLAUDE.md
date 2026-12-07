# nodus-store-sql — Claude instructions

## What this is, and where it sits

SQLAlchemy-backed persistence adapters for three durable record types: `RunStore`
(run lifecycle, optimistic locking), `EventStore` (append-only audit trail) and
`JobStore` (job queue with atomic claiming), behind `SqlStore`, plus async twins behind
`AsyncSqlStore`. Tables: `nodus_runs`, `nodus_events`, `nodus_jobs`. Published to
**PyPI** as `nodus-store-sql`.

- It does **not** depend on `nodus-lang` and imports nothing from it; its only runtime
  dependency is `sqlalchemy>=2.0`. It is therefore **not** a registered dependent:
  nodus-lang's release gates do not run this suite.
- No first-party package declares a dependency on it (`nodus-sdk`'s `[sql]` extra
  pulls `sqlalchemy`, not this package).
- It was promoted from the incubator scaffold `packages/nodus-store-sql` in the language
  repo (`C:\dev\Coding Language`). The spec it implements is
  `docs/ecosystem/NODUS_STORE_SQL.md` there; the working notes are
  `docs/ecosystem/COMPANION_REPOS.md` § nodus-store-sql.
- **No Alembic.** `create_all()` is a dev bootstrap; a production user manages
  migrations. It does not own workflow, retry or scheduler policy.

## Running and testing

```powershell
cd C:\dev\nodus-store-sql
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m ruff check .
```

The language repo's `.venv` has this package installed editable (from `src/`), so the
tests import the working tree. In another venv, `pip install -e ".[dev]"` first: the
code is under `src/` and the tests do not add it to the path.

The async tests use `sqlite+aiosqlite:///:memory:` and need `aiosqlite` (in the
`[async]` and `[dev]` extras). A `ModuleNotFoundError: aiosqlite` means the extra is
missing, not a bug.

Ruff is not configured or enforced here, and is not clean today (one unused import in
`orm.py`); it is not a gate.

**The tests can run against any database.** `NODUS_STORE_SQL_TEST_URL` (sync) and
`NODUS_STORE_SQL_TEST_ASYNC_URL` (async) select one; unset, each test gets a fresh
in-memory SQLite. When set, `build_store()` drops and recreates the tables per test, so
point them only at a throwaway database. PostgreSQL 18 runs locally as a Windows service,
but its credentials aren't recorded here; CI's `postgres` job is the PostgreSQL check.

**CI** (`.github/workflows/ci.yml`, since 2026-12-06) has two jobs:
- **`test`**, the required status check on `main` (branches up to date, applied to
  admins). It runs:
  - pytest on Python 3.11, 3.12 and 3.13 (SQLite);
  - pytest against `sqlalchemy==2.0.0`, the floor (installs now get 2.1);
  - the build, `twine check`, and `.github/wheel_smoke.py` against the wheel installed
    with `[async]`. The smoke test runs both README examples.

  If the job is renamed, the protection rule has to change with it.
- **`postgres`**, not required: the same suite against a `postgres:16` service, sync
  through `postgresql+psycopg` and async through `postgresql+psycopg_async`.

There is no `dependents` job: no first-party package depends on this one. On
2026-12-06: 47 passed on SQLAlchemy 2.1.10, on 2.0.0, and on persistent SQLite files.

## Version

`pyproject.toml` (`version =`) is the only place. There is no `__version__` in the
package and no test that pins it.

## Release

1. Bump `pyproject.toml`; run the suite.
2. PR to `main` and merge it.
3. Build from a clean `git worktree` of the merged `main` into a scratch directory:
   `python -m build` → `python -m twine check`. Update `CHANGELOG.md` (`[Unreleased]` →
   `[X.Y.Z] — date`) and the README status line in the release PR.
4. `python -m twine upload dist/nodus_store_sql-X.Y.Z*` (account-scoped token in
   `~/.pypirc`). **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds. 0.1.0
   has neither; 0.2.0 (2026-12-06) is the first tagged one.
6. `pip install nodus-store-sql==X.Y.Z` in a fresh venv to confirm. PyPI's JSON API and
   simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`, and it is protected** (since 2026-12-06): a PR, the `test`
  check and an up-to-date branch are required, for admins too. An old `master` branch no
  longer exists on GitHub (checked 2026-12-06); the language repo's notes may still say
  "branch `master`".
- Branch, PR, the user merges. Commit with the
  `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>` trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge,
  even after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` (since 2026-12-06): entries go in `[Unreleased]` in the same PR as the change.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, replaced each session, never committed.
- Write files containing backslashes with the editor tools, not shell heredocs.
