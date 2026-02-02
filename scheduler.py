from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime
from pytz import timezone

from flows.morning_flow import send_morning
from flows.evening_flow import start_evening

scheduler = AsyncIOScheduler()
TZ = timezone("Asia/Almaty")  # поменяй, если нужно


def start_scheduler(bot, user_id: int):
    if scheduler.running:
        return

    scheduler.add_job(
        send_morning,
        trigger="cron",
        hour=8,
        minute=0,
        args=[bot, user_id],
        timezone=TZ,
        id="morning_job",
        replace_existing=True,
    )

    scheduler.add_job(
        start_evening,
        trigger="cron",
        hour=22,
        minute=0,
        args=[bot, user_id],
        timezone=TZ,
        id="evening_job",
        replace_existing=True,
    )

    scheduler.start()
