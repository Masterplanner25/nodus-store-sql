"""Smoke-test the installed wheel. Run by CI from /tmp, so the checkout can't
shadow it.

Checks py.typed and LICENSE ship, SQLAlchemy is the only runtime requirement,
and the README's Usage and Async examples run to their documented output
(the async one with the [async] extra installed).
"""
import asyncio
import importlib.metadata
import importlib.resources
import os
import tempfile
from datetime import datetime, timezone

import nodus_store_sql
from nodus_store_sql import AsyncSqlStore, RunRecord, SqlStore, SqlStoreConfig

assert "/tmp/wheel-venv/" in nodus_store_sql.__file__, nodus_store_sql.__file__
assert importlib.resources.files("nodus_store_sql").joinpath("py.typed").is_file(), "py.typed missing"
assert any(f.name == "LICENSE" for f in importlib.metadata.files("nodus-store-sql")), "LICENSE missing"
requires = [r for r in (importlib.metadata.requires("nodus-store-sql") or []) if "extra ==" not in r]
assert [r.split(">")[0].split("=")[0].strip() for r in requires] == ["sqlalchemy"], requires

# The README's Usage example, on a file database.
with tempfile.TemporaryDirectory() as tmp:
    store = SqlStore(SqlStoreConfig(database_url=f"sqlite:///{os.path.join(tmp, 'nodus.db')}"))
    store.create_all()
    now = datetime.now(timezone.utc)
    store.runs.create(RunRecord("run-001", "flow", "pending", None, "trace-abc",
                                None, "user-1", None, 1, now, now))
    run = store.runs.set_status("run-001", "running")
    assert (run.status, run.version) == ("running", 2), run
    store.engine.dispose()


# The README's Async example.
async def main():
    store = AsyncSqlStore(SqlStoreConfig(database_url="sqlite+aiosqlite:///:memory:"))
    await store.create_all()
    now = datetime.now(timezone.utc)
    await store.runs.create(RunRecord("run-002", "flow", "pending", None, None,
                                      None, None, None, 1, now, now))
    run = await store.runs.get("run-002")
    await store.engine.dispose()
    return run


run = asyncio.run(main())
assert (run.run_id, run.status) == ("run-002", "pending"), run

print("ok", importlib.metadata.version("sqlalchemy"), nodus_store_sql.__file__)
