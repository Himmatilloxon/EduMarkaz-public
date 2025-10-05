from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from shared.database import async_session
from edumarkaz_backend.app.cruds.billing.subscription import check_and_deactivate_expired_subscriptions
from edumarkaz_backend.app.cruds.education_center import update_centers_with_scores
from edumarkaz_backend.app.utils.update_center_max_score import update_center_max_score

async def update_scores_job():
    async with async_session() as db:
        await update_centers_with_scores(db)

async def update_max_score_job():
    async with async_session() as db:
        await update_center_max_score(db)

async def deactivate_expired_subscriptions_job():
    async with async_session() as db:
        await check_and_deactivate_expired_subscriptions(db)

def start_edumarkaz_scheduler(scheduler: AsyncIOScheduler):
    scheduler.add_job(update_scores_job, CronTrigger(hour="*/12"), id="update_scores", replace_existing=True)
    scheduler.add_job(update_max_score_job, CronTrigger(hour="*/12"), id="update_max_score", replace_existing=True)
    scheduler.add_job(deactivate_expired_subscriptions_job, CronTrigger(hour="*/1"), id="deactivate_subs", replace_existing=True)
