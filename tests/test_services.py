"""Integration checks with CI services, never external credentials."""
import os
import asyncio
import pytest
from pipeline.store import connect,save
from pipeline.observations import normalize
from pipeline.postgres import sync

def test_postgres_roundtrip(tmp_path):
    url=os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("PostgreSQL service not configured")
    import psycopg
    local=connect(tmp_path/"data.db")
    try:
        save(local,[normalize({"fecha":"2025-01-01","indicativo":"TEST","tmax":"12"})])
        with psycopg.connect(url) as target:
            sync(local,target)
            sync(local,target)
            assert target.execute("SELECT count(*),max(temp_max) FROM observations WHERE station='TEST'").fetchone()==(1,12)
    finally:
        local.close()

def test_redis_roundtrip(monkeypatch):
    url=os.getenv("TEST_REDIS_URL")
    if not url:
        pytest.skip("Redis service not configured")
    from backend.app.cache import cached,put,key_for
    monkeypatch.setenv("REDIS_URL",url)
    async def run():
        key=key_for({"integration":"test"})
        await put(key,{"hello":"world"},ttl=30)
        assert await cached(key)=={"hello":"world"}
    asyncio.run(run())
