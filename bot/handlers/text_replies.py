import logging

from aiogram import Router, F
from aiogram.types import Message

from bot.database import log_interaction, update_last_active, get_user_day

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text)
async def on_text_message(message: Message):
    """Handle text replies from users at various funnel stages."""
    user_id = message.from_user.id
    text = message.text.strip().lower()
    day = await get_user_day(user_id)

    await update_last_active(user_id)

    # Day 1: «+» after taking the scheme
    if text == "+" and day in (1, 2):
        await log_interaction(user_id, 1, "text_reply", "+")
        await message.answer(
            "Огонь! Рад, что забрал. Внедряй — и результат не заставит себя ждать."
        )
        return

    # Day 8: «сделал» challenge
    if text in ("сделал", "сделала", "готово", "done") and day in (8, 9, 10):
        await log_interaction(user_id, 8, "text_reply", "challenge_done")
        await message.answer(
            "Красавчик! Ты в числе первых, кто реально внедряет.\n\n"
            "Держи секретный бонус — ссылка придёт в следующем сообщении. "
            "А пока — продолжай в том же духе!"
        )
        return

    # Day 14: Q&A — free question
    if day in (14, 15, 16):
        await log_interaction(user_id, 14, "text_reply", text[:200])
        await message.answer(
            "Спасибо за вопрос! Передал команде — ответим в ближайшее время."
        )
        return

    # General fallback for any other text during funnel
    if day > 0:
        await log_interaction(user_id, day, "text_reply", text[:200])
