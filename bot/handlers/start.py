import logging

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.database import add_user
from bot.keyboards import quiz_q1_keyboard

logger = logging.getLogger(__name__)
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    user_id = message.from_user.id
    is_new = await add_user(user_id)

    if is_new:
        logger.info(f"New user: {user_id}")
        await message.answer(
            "Привет! Рад, что ты здесь 👋\n\n"
            "Чтобы я дал тебе максимально полезные материалы, "
            "ответь на 3 быстрых вопроса (займёт 30 секунд).\n\n"
            "Кто ты сейчас?",
            reply_markup=quiz_q1_keyboard(),
        )
    else:
        await message.answer(
            "Ты уже зарегистрирован! Материалы продолжат приходить по расписанию."
        )
