import argparse
import atexit
import logging
import os
import signal
import sys
from datetime import datetime, timezone
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import settings
from app.pipelines.sync_prices import run_market_data_sync

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("raitha_mitra.scheduler_worker")

LOCK_FILE = "scheduler.lock"


def acquire_process_lock() -> bool:
    """
    Prevents running multiple uncontrolled copies of the same scheduler.
    """
    if os.path.exists(LOCK_FILE):
        try:
            with open(LOCK_FILE, "r") as f:
                pid = int(f.read().strip())
            # Check if PID is still alive on Windows/Unix
            import psutil
            if psutil.pid_exists(pid):
                logger.error(f"Scheduler is already running with PID {pid}. Exiting to prevent duplicate workers.")
                return False
        except (ValueError, Exception):
            pass

    try:
        with open(LOCK_FILE, "w") as f:
            f.write(str(os.getpid()))
        return True
    except Exception as e:
        logger.error(f"Could not create lock file {LOCK_FILE}: {e}")
        return False


def release_process_lock():
    """Cleans up the single-instance lock file upon exit."""
    if os.path.exists(LOCK_FILE):
        try:
            os.remove(LOCK_FILE)
            logger.info("Scheduler process lock released.")
        except Exception:
            pass


def execute_scheduled_sync():
    """
    Scheduled job callback.
    - No overlapping jobs (enforced by max_instances=1).
    - Logs every execution.
    - Does not claim data is real-time.
    """
    logger.info("=== Starting scheduled government agricultural market price sync ===")
    start = datetime.now(timezone.utc)
    try:
        log = run_market_data_sync(trigger_type="scheduler")
        duration = (datetime.now(timezone.utc) - start).total_seconds()
        logger.info(
            f"Scheduled sync finished in {duration:.2f}s: status={log.status}, "
            f"fetched={log.records_fetched}, inserted={log.records_inserted}, "
            f"updated={log.records_updated}, rejected={log.records_rejected}"
        )
    except Exception as exc:
        logger.exception(f"Scheduled sync failed with unexpected exception: {exc}")


def start_scheduler(interval_minutes: int | None = None, run_now: bool = False):
    """
    Initializes and starts the APScheduler worker process.
    """
    if not acquire_process_lock():
        sys.exit(1)

    atexit.register(release_process_lock)

    interval = interval_minutes or settings.DATA_SYNC_INTERVAL_MINUTES
    logger.info(f"Initializing RAITHA MITRA market synchronization worker (Interval: {interval} minutes)")

    scheduler = BlockingScheduler()

    # Add single-instance job with overlap protection and coalescing
    scheduler.add_job(
        func=execute_scheduled_sync,
        trigger=IntervalTrigger(minutes=interval),
        id="govt_market_price_sync_job",
        name="Government Agricultural Market Price Ingestion",
        max_instances=1,        # Prevents overlapping executions
        coalesce=True,          # Coalesces missed executions into a single run
        misfire_grace_time=300, # 5-minute grace period
    )

    # Graceful shutdown handler
    def shutdown_handler(signum, frame):
        logger.info(f"Received termination signal ({signum}). Gracefully stopping scheduler...")
        scheduler.shutdown(wait=False)
        release_process_lock()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)

    if run_now:
        logger.info("Immediate synchronization requested on startup.")
        execute_scheduled_sync()

    logger.info(f"Scheduler worker running. Next job in {interval} minutes. Press Ctrl+C to stop.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler worker stopped.")
    finally:
        release_process_lock()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RAITHA MITRA AI Agricultural Data Ingestion Scheduler")
    parser.add_argument("--interval", type=int, default=None, help="Sync interval in minutes (default from env: DATA_SYNC_INTERVAL_MINUTES)")
    parser.add_argument("--now", action="store_true", help="Execute sync immediately on startup before waiting for schedule")
    args = parser.parse_args()

    start_scheduler(interval_minutes=args.interval, run_now=args.now)
