import os

import pytest

pytestmark = pytest.mark.integration


def test_redis_memory_integration():
    # This test requires REDIS_URL to point to a running Redis instance
    url = os.getenv("REDIS_URL")
    if not url:
        pytest.skip("REDIS_URL not set; skipping integration test")
    from core.memory_redis import RedisMemory

    mem = RedisMemory(url=url)
    if not mem.available:
        pytest.skip("Redis client or server unavailable; skipping")

    session = "it-session"
    mem.append(session, role="user", text="hello")
    ctx = mem.get_context(session)
    assert any(t.text == "hello" for t in ctx)
