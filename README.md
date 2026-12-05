# nodus-store-sql

> **Status:** v0.1.0 — published on [PyPI](https://pypi.org/project/nodus-store-sql/).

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
`record.version`, increments it, and raises `OptimisticLockError` otherwise.
`set_status` is a `get` followed by `update`.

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
