from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from shared.database import async_session
from shared.app.cruds.geocode.api_key_usage import reset_monthly_usage

async def reset_google_keys_monthly():
    async with async_session() as db:
        await reset_monthly_usage(db)

def start_shared_scheduler(scheduler: AsyncIOScheduler):
    scheduler.add_job(
        reset_google_keys_monthly,
        trigger=CronTrigger(day=1, hour=0, minute=0),
        id="reset_google_keys_monthly",
        replace_existing=True,
    )
