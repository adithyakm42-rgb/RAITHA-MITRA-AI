import os
import pytest
from app.workers.scheduler import acquire_process_lock, release_process_lock, LOCK_FILE


def test_scheduler_process_lock():
    # Clean any stale lock
    release_process_lock()
    assert not os.path.exists(LOCK_FILE)

    # First acquisition must succeed
    assert acquire_process_lock() is True
    assert os.path.exists(LOCK_FILE)

    with open(LOCK_FILE, "r") as f:
        pid = int(f.read().strip())
    assert pid == os.getpid()

    # Second acquisition by active process should detect running PID and fail
    assert acquire_process_lock() is False

    # Clean up lock
    release_process_lock()
    assert not os.path.exists(LOCK_FILE)
