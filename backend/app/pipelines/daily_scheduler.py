import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.pipelines.sync_historical_prices import run_historical_sync

logger = logging.getLogger("raitha_mitra.daily_scheduler")

scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def scheduled_historical_sync():
    logger.info("Starting scheduled historical price collection")

    try:
        result = run_historical_sync(
            states=["Karnataka"],
            trigger_type="scheduler",
            page_size=100,
            max_pages_per_state=10,
        )

        logger.info("Scheduled historical sync result: %s", result)

    except Exception:
        logger.exception("Scheduled historical sync failed")


def start_scheduler():
    if scheduler.running:
        logger.info("Scheduler already running")
        return

    scheduler.add_job(
        scheduled_historical_sync,
        trigger=CronTrigger(
            hour=18,
            minute=0,
            timezone="Asia/Kolkata",
        ),
        id="daily_karnataka_historical_sync",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    scheduler.start()
    logger.info("Daily historical scheduler started: 6:00 PM IST")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Daily historical scheduler stopped")