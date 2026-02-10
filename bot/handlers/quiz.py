import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery

from bot.database import update_quiz_answer, complete_quiz, log_interaction, get_quiz_step
from bot.keyboards import quiz_q2_keyboard, quiz_q3_keyboard
from bot.sender import send_day_messages
from content.messages import LINK_SCHEMA

logger = logging.getLogger(__name__)
router = Router()

SEGMENT_NAMES = {
    "newbie": "новичок",
    "middle": "с опытом",
    "advanced": "продвинутый",
}

LEAD_MAGNET_TEXT = {
    "newbie": (
        "Отлично! Ты в самом начале пути — и это круто, потому что можешь сразу "
        "делать правильно.\n\n"
        "Подготовил для тебя схему запуска на 120+ млн — адаптировал под твой уровень. "
        "Здесь простыми шагами показано, как стартовать с нуля. Забирай:"
    ),
    "middle": (
        "Круто, у тебя уже есть опыт! Значит, сможешь выжать максимум из материалов.\n\n"
        "Подготовил для тебя схему запуска на 120+ млн — с фокусом на методологию "
        "и инструменты для роста. Забирай:"
    ),
    "advanced": (
        "Впечатляет! Раз ты уже делаешь запуски — тебе будут интересны "
        "детали масштабирования.\n\n"
        "Подготовил схему запуска на 120+ млн — обрати внимание на системы "
        "и командные процессы. Забирай:"
    ),
}


# === QUESTION 1 ===
@router.callback_query(F.data.startswith("quiz_q1_"))
async def on_quiz_q1(callback: CallbackQuery):
    user_id = callback.from_user.id
    answer = callback.data.split("_")[-1]  # a, b, c

    step = await get_quiz_step(user_id)
    if step >= 1:
        await callback.answer("Ты уже ответил на этот вопрос!")
        return

    await update_quiz_answer(user_id, 1, answer)
    await log_interaction(user_id, 0, "quiz_answer", f"q1={answer}")
    await callback.answer()

    await callback.message.answer(
        "Какой у тебя текущий доход в онлайне?",
        reply_markup=quiz_q2_keyboard(),
    )


# === QUESTION 2 ===
@router.callback_query(F.data.startswith("quiz_q2_"))
async def on_quiz_q2(callback: CallbackQuery):
    user_id = callback.from_user.id
    answer = callback.data.split("_")[-1]

    step = await get_quiz_step(user_id)
    if step >= 2:
        await callback.answer("Ты уже ответил на этот вопрос!")
        return

    await update_quiz_answer(user_id, 2, answer)
    await log_interaction(user_id, 0, "quiz_answer", f"q2={answer}")
    await callback.answer()

    await callback.message.answer(
        "Что для тебя сейчас важнее всего?",
        reply_markup=quiz_q3_keyboard(),
    )


# === QUESTION 3 (final) ===
@router.callback_query(F.data.startswith("quiz_q3_"))
async def on_quiz_q3(callback: CallbackQuery):
    user_id = callback.from_user.id
    answer = callback.data.split("_")[-1]

    step = await get_quiz_step(user_id)
    if step >= 3:
        await callback.answer("Квиз уже пройден!")
        return

    await update_quiz_answer(user_id, 3, answer)
    await log_interaction(user_id, 0, "quiz_answer", f"q3={answer}")
    await callback.answer()

    segment = await complete_quiz(user_id)
    logger.info(f"User {user_id} completed quiz, segment: {segment}")

    # Send personalized lead magnet
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="ЗАБРАТЬ СХЕМУ", url=LINK_SCHEMA)]
    ])

    text = LEAD_MAGNET_TEXT.get(segment, LEAD_MAGNET_TEXT["newbie"])
    await callback.message.answer(text, reply_markup=kb)

    # Start day 1 messages
    await send_day_messages(callback.bot, user_id, day=1, segment=segment)
