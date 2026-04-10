import os
import threading
import time

import pytest

pytestmark = pytest.mark.integration


def test_concurrent_appends_to_redis(session_id="lock-test-session"):
    url = os.getenv("REDIS_URL")
    if not url:
        pytest.skip("REDIS_URL not set; skipping integration test")
    from core.memory_redis import RedisMemory

    mem = RedisMemory(url=url)
    if not mem.available:
        pytest.skip("Redis or redis client not available; skipping")

    # ensure a clean session
    mem.clear_session(session_id)

    # worker that appends N messages
    def worker(idx, n=100):
        for i in range(n):
            mem.append(session_id, role="user", text=f"worker-{idx}-{i}")
            # small sleep to increase interleaving
            time.sleep(0.001)

    threads = []
    tcount = 5
    per_thread = 100
    for i in range(tcount):
        t = threading.Thread(target=worker, args=(i, per_thread))
        t.start()
        threads.append(t)

    for t in threads:
        t.join(timeout=30)

    # fetch all turns
    turns = mem.get_context(session_id, limit=None)
    texts = [t.text for t in turns]
    # expect tcount * per_thread messages
    assert len(texts) == tcount * per_thread
    # basic sanity: some known messages exist
    assert "worker-0-0" in texts
    assert "worker-4-99" in texts
