import asyncio
import logging
from datetime import timedelta
from pathlib import Path

from aiogram import Bot
from aiogram.types import FSInputFile

from bot.database import deactivate_user, update_last_active
from bot.keyboards import build_keyboard, build_callback_keyboard, build_mixed_keyboard
from content.messages import DAY_MESSAGES

logger = logging.getLogger(__name__)

VALID_MESSAGE_KEYS = {
    "text", "photo", "buttons", "callback_buttons", "delay_hours", "delay_minutes",
    "delay_seconds", "segment_content", "open_loop",
}

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CAPTION_MAX_LENGTH = 1024


def validate_messages():
    """Validate DAY_MESSAGES keys on startup. Raises ValueError on unknown keys."""
    for day, messages in DAY_MESSAGES.items():
        for i, msg in enumerate(messages):
            unknown = set(msg.keys()) - VALID_MESSAGE_KEYS
            if unknown:
                raise ValueError(
                    f"DAY_MESSAGES[{day}][{i}]: неизвестные ключи {unknown}. "
                    f"Допустимые: {VALID_MESSAGE_KEYS}"
                )


def _resolve_text(message: dict, segment: str | None) -> str:
    """Resolve message text, applying segment_content if available."""
    text = message.get("text", "")

    # If segment_content exists, use segment-specific text
    segment_content = message.get("segment_content")
    if segment_content and segment:
        seg_text = segment_content.get(segment)
        if seg_text:
            if text:
                text = text + "\n\n" + seg_text
            else:
                text = seg_text

    # Append open_loop if present
    open_loop = message.get("open_loop")
    if open_loop:
        text = text + "\n\n" + open_loop

    return text


def _build_reply_markup(message: dict):
    """Build appropriate keyboard from message definition."""
    url_buttons = message.get("buttons", [])
    cb_buttons = message.get("callback_buttons", [])

    if url_buttons and cb_buttons:
        return build_mixed_keyboard(url_buttons=url_buttons, callback_buttons=cb_buttons)
    elif cb_buttons:
        return build_callback_keyboard(cb_buttons)
    elif url_buttons:
        return build_keyboard(url_buttons)
    return None


async def send_message_to_user(
    bot: Bot,
    user_id: int,
    message: dict,
    segment: str | None = None,
):
    """Send a single message to user with optional buttons, photo and segment content."""
    try:
        text = _resolve_text(message, segment)
        if not text and not message.get("photo"):
            return

        keyboard = _build_reply_markup(message)
        photo_path = message.get("photo")

        if photo_path:
            full_path = PROJECT_ROOT / photo_path
            photo_file = FSInputFile(full_path)

            if text and len(text) <= CAPTION_MAX_LENGTH:
                await bot.send_photo(
                    chat_id=user_id,
                    photo=photo_file,
                    caption=text,
                    reply_markup=keyboard,
                )
            else:
                await bot.send_photo(chat_id=user_id, photo=photo_file)
                if text:
                    await bot.send_message(
                        chat_id=user_id,
                        text=text,
                        reply_markup=keyboard,
                    )
        else:
            await bot.send_message(
                chat_id=user_id,
                text=text,
                reply_markup=keyboard,
            )
        await update_last_active(user_id)
    except Exception as e:
        logger.error(f"Failed to send message to {user_id}: {e}")
        if "blocked" in str(e).lower() or "deactivated" in str(e).lower():
            await deactivate_user(user_id)


async def _send_delayed(
    bot: Bot,
    user_id: int,
    message: dict,
    delay_seconds: float,
    segment: str | None = None,
):
    """Wait and then send a message."""
    await asyncio.sleep(delay_seconds)
    await send_message_to_user(bot, user_id, message, segment)


async def send_day_messages(
    bot: Bot,
    user_id: int,
    day: int,
    segment: str | None = None,
):
    """Send all messages for a specific day to a user, respecting delays."""
    if day not in DAY_MESSAGES:
        return

    messages = DAY_MESSAGES[day]

    for msg in messages:
        hours = msg.get("delay_hours", 0)
        minutes = msg.get("delay_minutes", 0)
        seconds = msg.get("delay_seconds", 0)
        total_delay = timedelta(hours=hours, minutes=minutes, seconds=seconds)
        delay_sec = total_delay.total_seconds()

        if delay_sec == 0:
            await send_message_to_user(bot, user_id, msg, segment)
        else:
            asyncio.create_task(
                _send_delayed(bot, user_id, msg, delay_sec, segment)
            )
