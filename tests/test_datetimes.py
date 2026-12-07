"""#4: datetimes round-trip as aware UTC on every backend, sync and async.

Runs against NODUS_STORE_SQL_TEST_URL / _ASYNC_URL when set (CI's `postgres`
job), else in-memory SQLite, where the bug was: SQLite stored a datetime with
its offset dropped and returned it naive.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from nodus_store_sql import EventRecord, JobRecord, RunRecord
from test_nodus_store_sql import build_store
from test_nodus_store_sql_async import build_store as build_async_store

UTC = timezone.utc
PLUS2 = timezone(timedelta(hours=2))
T0 = datetime(2026, 1, 1, 12, 0, 0, 123456, tzinfo=UTC)


def _run(run_id, at):
    return RunRecord(run_id, "flow", "pending", None, None, None, None, None, 1, at, at, at)


def _event(event_id, at):
    return EventRecord(event_id, "step", None, None, "r", None, None, None, 1, at)


def _job(job_id, at, scheduled_for=None):
    return JobRecord(job_id, "task", "pending", None, None, None, None, 0, 1,
                     scheduled_for, None, None, None, at, at)


def _assert_utc(value, instant):
    assert value.tzinfo is not None and value.utcoffset() == timedelta(0), value
    assert value == instant


def test_records_round_trip_equal():
    store = build_store()
    run, event, job = _run("r", T0), _event("e", T0), _job("j", T0, T0)
    store.runs.create(run)
    store.events.append(event)
    store.jobs.create(job)
    # Through 0.1.0, on SQLite: every datetime came back naive, so none of these
    # were equal, and `T0 - value` raised TypeError.
    assert store.runs.get("r") == run
    assert store.events.list_for_run("r") == [event]
    assert store.jobs.get("j") == job
    assert T0 - store.runs.get("r").created_at == timedelta(0)


def test_a_non_utc_value_keeps_its_instant():
    store = build_store()
    local = T0.astimezone(PLUS2)                      # 14:00+02:00, the same instant
    store.runs.create(_run("r", local))
    # Through 0.1.0, SQLite stored "14:00" and read back 14:00 naive: 2 hours off.
    _assert_utc(store.runs.get("r").created_at, T0)


def test_a_naive_value_is_taken_as_utc():
    store = build_store()
    store.runs.create(_run("r", T0.replace(tzinfo=None)))
    _assert_utc(store.runs.get("r").created_at, T0)


def test_due_before_compares_instants_across_offsets():
    store = build_store()
    store.jobs.create(_job("due", T0, scheduled_for=T0))                    # 12:00 UTC
    store.jobs.create(_job("later", T0, scheduled_for=T0 + timedelta(hours=1)))
    # 13:30+02:00 is 11:30 UTC: before both. Through 0.1.0 on SQLite, compared as
    # text against "12:00", it counted as after the first.
    assert store.jobs.list_pending(due_before=(T0 - timedelta(minutes=30)).astimezone(PLUS2)) == []
    due = store.jobs.list_pending(due_before=(T0 + timedelta(minutes=30)).astimezone(PLUS2))
    assert [j.job_id for j in due] == ["due"]


@pytest.mark.asyncio
async def test_async_records_round_trip_equal():
    store = await build_async_store()
    run, job = _run("r", T0.astimezone(PLUS2)), _job("j", T0, T0)
    await store.runs.create(run)
    await store.jobs.create(job)
    back = await store.runs.get("r")
    _assert_utc(back.created_at, T0)
    _assert_utc(back.completed_at, T0)
    assert await store.jobs.get("j") == job
    await store.engine.dispose()
