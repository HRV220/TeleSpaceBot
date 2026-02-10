import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from aiogram import Bot

from bot.config import TIMEZONE, BROADCAST_HOUR, BROADCAST_MINUTE, TOTAL_DAYS
from bot.database import (
    get_active_users, update_user_day, get_inactive_users,
    get_users_not_purchased_after_predzapis,
)
from bot.sender import send_day_messages
from bot.keyboards import retarget_keyboard, retarget_not_purchased_keyboard

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone=TIMEZONE)


async def daily_broadcast(bot: Bot):
    """Main daily task: send messages to all active users based on their current day."""
    logger.info("Running daily broadcast...")
    users = await get_active_users()

    for user in users:
        user_id = user["user_id"]
        current_day = user["current_day"]
        segment = user.get("segment")

        if current_day > TOTAL_DAYS:
            await update_user_day(user_id, current_day)
            continue

        start_date = datetime.fromisoformat(user["start_date"])
        days_since_start = (datetime.now() - start_date).days

        expected_day = days_since_start + 1

        if expected_day <= 1:
            continue

        if expected_day > current_day:
            await send_day_messages(bot, user_id, current_day, segment=segment)
            await update_user_day(user_id, current_day + 1)

    logger.info("Daily broadcast completed.")


async def retarget_inactive(bot: Bot):
    """Send reactivation messages to users inactive for 2+ days."""
    logger.info("Running retarget check...")
    users = await get_inactive_users()

    for user in users:
        user_id = user["user_id"]
        try:
            await bot.send_message(
                chat_id=user_id,
                text=(
                    "Эй, давно тебя не было!\n\n"
                    "Я тут подготовил кое-что специально для тех, кто пропустил. "
                    "Что из этого хочешь посмотреть?"
                ),
                reply_markup=retarget_keyboard(),
            )
            logger.info(f"Retarget message sent to {user_id}")
        except Exception as e:
            logger.error(f"Failed to retarget {user_id}: {e}")

    logger.info(f"Retarget completed. Sent to {len(users)} users.")


async def dojim_not_purchased(bot: Bot):
    """Send follow-up to users in predzapis who didn't purchase after day 15."""
    logger.info("Running dojim check...")
    users = await get_users_not_purchased_after_predzapis()

    for user in users:
        user_id = user["user_id"]
        try:
            await bot.send_message(
                chat_id=user_id,
                text=(
                    "Привет! Ты был в предзаписи на ФЗ, но я заметил, "
                    "что ты не завершил оплату.\n\n"
                    "Наверняка есть причина. Расскажи, что останавливает — "
                    "может, я помогу."
                ),
                reply_markup=retarget_not_purchased_keyboard(),
            )
            logger.info(f"Dojim message sent to {user_id}")
        except Exception as e:
            logger.error(f"Failed to dojim {user_id}: {e}")

    logger.info(f"Dojim completed. Sent to {len(users)} users.")


def setup_scheduler(bot: Bot):
    """Configure and start the scheduler."""
    # Daily broadcast at noon
    scheduler.add_job(
        daily_broadcast,
        CronTrigger(hour=BROADCAST_HOUR, minute=BROADCAST_MINUTE, timezone=TIMEZONE),
        args=[bot],
        id="daily_broadcast",
        replace_existing=True,
    )

    # Retarget inactive users every 12 hours
    scheduler.add_job(
        retarget_inactive,
        IntervalTrigger(hours=12, timezone=TIMEZONE),
        args=[bot],
        id="retarget_inactive",
        replace_existing=True,
    )

    # Dojim not purchased — daily at 18:00
    scheduler.add_job(
        dojim_not_purchased,
        CronTrigger(hour=18, minute=0, timezone=TIMEZONE),
        args=[bot],
        id="dojim_not_purchased",
        replace_existing=True,
    )

    scheduler.start()
    logger.info(
        f"Scheduler started. Daily broadcast at {BROADCAST_HOUR}:{BROADCAST_MINUTE:02d} MSK. "
        f"Retarget every 12h. Dojim at 18:00 MSK."
    )
