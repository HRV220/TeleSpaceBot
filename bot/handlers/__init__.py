from aiogram import Dispatcher

from bot.handlers.start import router as start_router
from bot.handlers.quiz import router as quiz_router
from bot.handlers.callbacks import router as callbacks_router
from bot.handlers.text_replies import router as text_replies_router


def setup_routers(dp: Dispatcher):
    dp.include_router(start_router)
    dp.include_router(quiz_router)
    dp.include_router(callbacks_router)
    # text_replies must be last — it catches all text messages
    dp.include_router(text_replies_router)
