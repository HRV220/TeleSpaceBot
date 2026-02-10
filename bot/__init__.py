import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from bot.config import BOT_TOKEN
from bot.database import init_db
from bot.handlers import setup_routers
from bot.scheduler import setup_scheduler
from bot.sender import validate_messages

logger = logging.getLogger(__name__)


async def main():
    validate_messages()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    setup_routers(dp)
    await init_db()
    await bot.set_my_commands([BotCommand(command="start", description="Запустить бота")])
    setup_scheduler(bot)

    logger.info("Bot started!")
    await dp.start_polling(bot)
