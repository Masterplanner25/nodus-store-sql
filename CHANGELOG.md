# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [0.2.0] — 2026-12-06

**`runs.update()` on a missing run raises a different error** (#3):
`RecordNotFoundError` instead of `OptimisticLockError`. Code that caught
`OptimisticLockError` for that case should catch `RecordNotFoundError`; code that
catches their base, `SqlStoreError`, is unaffected. Under the README's Compatibility
rules, a different error makes the next release a minor (0.2.0).

**On SQLite, datetimes now come back aware (UTC)** (#4), where they came back naive.
Code that compared a read-back value with a naive datetime (`datetime.utcnow()`, say)
will now raise `TypeError`; compare with an aware one (`datetime.now(timezone.utc)`)
instead. PostgreSQL already returned aware values.

### Fixed

- **#4: on SQLite, timezone-aware datetimes were read back naive, and stored as the
  wrong instant if not in UTC.** Every datetime column is `DateTime(timezone=True)`,
  but SQLite stores a datetime as text with its offset dropped. So a record didn't
  read back equal to the one written, arithmetic against an aware value raised
  `TypeError`, and `14:00+02:00` was stored and read back as `14:00`, two hours off and
  compared wrongly against UTC values (in `list_pending(due_before=...)`, for one).
  Every datetime column now uses `UTCDateTime`, a `TypeDecorator` in `orm.py`:
  - on write, it converts an aware value to UTC and takes a naive one as UTC;
  - on read, it attaches UTC to a naive value and converts an aware one to UTC;
  - query parameters compared with these columns go through the same conversion.

  This covers the sync and async stores, which share the models. The column type
  underneath is unchanged, so **no migration is needed**. Rows already written from a
  non-UTC value can't be corrected, since the offset was never stored. The stores' own
  timestamps were always UTC, so only caller-supplied non-UTC values are affected.
- **#3: `RunStore.update()` on a missing run raised `OptimisticLockError`.** The update
  is `UPDATE ... WHERE run_id = ? AND version = ?`, and any `rowcount != 1` was treated
  as a lost race, so "no such run" read as "someone else updated it". A caller retrying
  on `OptimisticLockError` would re-read `None` and have to special-case it. Meanwhile
  `JobStore.update()` and `RunStore.set_status()` raised `RecordNotFoundError` for a
  missing record. Now, when no row matches, the same session checks whether the run
  exists, and raises `RecordNotFoundError` if it doesn't. The success path is
  unchanged: one `UPDATE`. The same applies to `AsyncRunStore.update()`.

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

[0.2.0]: https://github.com/Masterplanner25/nodus-store-sql/releases/tag/v0.2.0
[0.1.0]: https://pypi.org/project/nodus-store-sql/0.1.0/
