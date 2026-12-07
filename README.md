# nodus-store-sql

> **Status:** v0.2.0 — published on [PyPI](https://pypi.org/project/nodus-store-sql/).

SQLAlchemy-backed persistence adapters for Nodus runs, events, and jobs.

Provides sync and async stores for the three core durable state surfaces:
`RunStore` (execution lifecycle), `EventStore` (append-only audit trail),
`JobStore` (background job queue with atomic claiming).

It does not depend on `nodus-lang`; its only runtime dependency is `sqlalchemy>=2.0`.
Requires Python 3.11 or later.

## Install

```bash
pip install nodus-store-sql           # sync only
pip install "nodus-store-sql[async]"  # + sqlalchemy[asyncio] and aiosqlite
```

SQLite works out of the box. For another database, install its SQLAlchemy driver
yourself (for example `psycopg` for `postgresql+psycopg://...`, or `asyncpg` for
`postgresql+asyncpg://...`); no extra installs one.

## Usage

```python
from datetime import datetime, timezone

from nodus_store_sql import RunRecord, SqlStore, SqlStoreConfig

store = SqlStore(SqlStoreConfig(database_url="sqlite:///nodus.db"))
store.create_all()  # creates nodus_runs, nodus_events, nodus_jobs tables

now = datetime.now(timezone.utc)
store.runs.create(RunRecord("run-001", "flow", "pending", None, "trace-abc",
                             None, "user-1", None, 1, now, now))
run = store.runs.get("run-001")
run = store.runs.set_status("run-001", "running")
print(run.status, run.version)
```

```text
running 2
```

`RunStore.update(record)` writes only if the stored `version` still equals
`record.version`, and increments it. If the run doesn't exist it raises
`RecordNotFoundError`, as `JobStore.update` and `set_status` do; if its version
has moved on it raises `OptimisticLockError`. Through 0.1.0 a missing run also
raised `OptimisticLockError` (#3). `set_status` is a `get` followed by `update`.
Both errors subclass `SqlStoreError`.

**Datetimes are stored and returned as aware UTC**, on every database. A value
you write with another offset is converted (same instant), and a naive one is
taken to be UTC. Query arguments such as `list_pending(due_before=...)` are
converted the same way. Through 0.1.0, SQLite stored a datetime with its offset
dropped and returned it naive: a record didn't read back equal to the one written,
and a value written as `14:00+02:00` came back as `14:00` (#4).

`create_all()` is a development bootstrap. There are no migrations (no Alembic);
manage schema changes yourself in production.

## Async

```python
import asyncio
from datetime import datetime, timezone

from nodus_store_sql import AsyncSqlStore, RunRecord, SqlStoreConfig


async def main() -> None:
    store = AsyncSqlStore(SqlStoreConfig(database_url="sqlite+aiosqlite:///:memory:"))
    await store.create_all()
    now = datetime.now(timezone.utc)
    await store.runs.create(RunRecord("run-002", "flow", "pending", None, None,
                                      None, None, None, 1, now, now))
    run = await store.runs.get("run-002")
    print(run.run_id, run.status)
    await store.engine.dispose()


asyncio.run(main())
```

```text
run-002 pending
```

## Tables

| Table | Store | Purpose |
|---|---|---|
| `nodus_runs` | `RunStore` | Execution lifecycle with optimistic locking |
| `nodus_events` | `EventStore` | Append-only audit trail; records carry `parent_event_id` and `sequence_index` |
| `nodus_jobs` | `JobStore` | Background job queue with atomic claiming (`claim_pending`) |

## Compatibility

What code and databases depend on:
- **The record types** (`RunRecord`, `EventRecord`, `JobRecord`): their fields and
  positional order, since callers construct them positionally.
- **The store methods and their errors**: `SqlStore` / `AsyncSqlStore`, `.runs`,
  `.events`, `.jobs`, and when `RecordNotFoundError` and `OptimisticLockError` are
  raised.
- **The table schemas** (`nodus_runs`, `nodus_events`, `nodus_jobs`). Existing
  databases hold these tables, and there are no migrations, so a schema change
  needs one written by hand.

**What counts as breaking:**

| Change | Effect on existing code | Kind |
|---|---|---|
| A record field removed, renamed or reordered | Construction and reads break | Breaking |
| A store method or error removed or renamed, or a different error raised | Callers' handling breaks | Breaking |
| A column removed, renamed or retyped, or a new non-nullable column | Existing databases no longer match | Breaking |
| A new nullable column, record field with a default, or method | None (existing databases need the column added) | Compatible, noted in the CHANGELOG |

Before 1.0, a compatible change takes a patch release and a breaking change a
minor release (0.x → 0.x+1). A breaking change's CHANGELOG entry opens by saying
what breaks.

## Tests

```bash
pip install -e ".[dev]"
pytest -q
```

The suite runs against a fresh in-memory SQLite database per test. To run it
against another database, set `NODUS_STORE_SQL_TEST_URL` (sync) and
`NODUS_STORE_SQL_TEST_ASYNC_URL` (async), and install the driver; the tables are
dropped and recreated per test, so use a throwaway database. CI runs it against
SQLite, SQLAlchemy 2.0.0 (the floor), and PostgreSQL 16.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and
[CHANGELOG.md](CHANGELOG.md). MIT — see [LICENSE](LICENSE).
