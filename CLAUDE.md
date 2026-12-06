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

**There is no CI in this repo.** A local run is the only check before merge. Ruff is not
configured or enforced here, and is not clean today (one unused import in `orm.py`).

## Version

`pyproject.toml` (`version =`) is the only place. There is no `__version__` in the
package and no test that pins it.

## Release

1. Bump `pyproject.toml`; run the suite.
2. PR to `main` and merge it.
3. Clear `dist/` (it holds older builds), then `python -m build` from a clean tree and
   `python -m twine check dist/*`.
4. `python -m twine upload dist/nodus_store_sql-X.Y.Z*` (account-scoped token in
   `~/.pypirc`). **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds.
6. `pip install nodus-store-sql==X.Y.Z` in a fresh venv to confirm. PyPI's JSON API and
   simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`, and it requires a PR.** `origin/master` also exists: its two
  extra commits (`llms.txt` and a README status line) were carried onto `main`, corrected,
  by the `docs-sweep` PR, so it holds nothing `main` lacks once that merges, and a checkout
  may still be sitting on `master`. The language repo's notes still say "branch `master`".
  Branch from `origin/main`; do not delete `master` without asking the user.
- Branch, PR, the user merges. Commit with the
  `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>` trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge,
  even after "not". Only use them for issues the change resolves.
- There is no `CHANGELOG.md`.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, replaced each session, never committed.
- Write files containing backslashes with the editor tools, not shell heredocs.
