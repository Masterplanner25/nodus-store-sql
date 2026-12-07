# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

- **`LICENSE`.** `pyproject.toml` always said MIT, but the repository had no license
  file and the 0.1.0 wheel shipped none. Also new: `SECURITY.md`, `CONTRIBUTING.md`
  and this changelog.
- **`py.typed`.** The package already had type hints, but without this marker mypy
  and other type checkers ignored them in an installed copy.
- **PyPI metadata.** Adds classifiers (Python 3.11–3.13, `Framework :: AsyncIO`,
  `Typing :: Typed`, database topics), keywords, and Changelog and Issues links.
  `license` is now the SPDX expression `"MIT"` with `license-files`.
- **README: "Compatibility".** Lists what callers and their databases rely on (the
  record types, store methods and errors, the table schemas) and which changes break
  them.
- **Tests can run against any database.** `NODUS_STORE_SQL_TEST_URL` and
  `NODUS_STORE_SQL_TEST_ASYNC_URL` select one (default: in-memory SQLite); its tables
  are dropped and recreated per test.

---

## [0.1.0] — 2026-06-05

Published to PyPI on 2026-06-05 (from commit `c2c8a3d`, 2026-05-30); no git tag was made.
Initial release, promoted from the incubator scaffold `packages/nodus-store-sql` in the
nodus-lang repo. `SqlStore` and `AsyncSqlStore` over SQLAlchemy 2.0, with `RunStore`
(run lifecycle with optimistic locking), `EventStore` (append-only audit trail) and
`JobStore` (job queue with atomic claiming), in the tables `nodus_runs`,
`nodus_events` and `nodus_jobs`. `create_all()` is a development bootstrap; there are
no migrations.

[0.1.0]: https://pypi.org/project/nodus-store-sql/0.1.0/
