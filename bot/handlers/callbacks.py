import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery

from bot.database import (
    log_interaction, update_last_active, get_user_day,
    set_in_predzapis, deactivate_user,
)
from content.messages import LINK_SCHEMA, LINK_CALCULATOR, LINK_PREDZAPIS

logger = logging.getLogger(__name__)
router = Router()


# ==========================================
# ДЕНЬ 2: Выбор бизнес-модели
# ==========================================

DAY2_RESPONSES = {
    "day2_model_1": "Отлично, значит завтрашний материал будет прямо для тебя — покажу пошаговый путь с нуля до первого миллиона.",
    "day2_model_2": "Понимаю. Я сам застрял на фрилансе на 3 года. Покажу, как выйти на новый уровень через запуски.",
    "day2_model_3": "Знакомо. WB — лотерея. Завтра покажу более предсказуемую модель с высоким чеком.",
    "day2_model_4": "Круто! Значит тебе будет интересно, как масштабировать запуски до 10+ млн. Скоро покажу.",
}


@router.callback_query(F.data.startswith("day2_model_"))
async def on_day2_model(callback: CallbackQuery):
    user_id = callback.from_user.id
    choice = callback.data
    await log_interaction(user_id, 2, "reaction", choice)
    await update_last_active(user_id)
    await callback.answer()

    response = DAY2_RESPONSES.get(choice, "Спасибо за ответ! Следи за следующими сообщениями.")
    await callback.message.answer(response)


# ==========================================
# ДЕНЬ 3: Этап пользователя
# ==========================================

DAY3_RESPONSES = {
    "day3_stage_1": (
        "Ты на старте — и это лучшая точка, потому что можешь сразу делать правильно.\n\n"
        "Мой совет: не трать время на поиск идеальной ниши. Выбери то, что знаешь, "
        "и сделай первый запуск. Первый миллион ближе, чем кажется.\n\n"
        "Кстати, в предзаписи на ФЗ я даю пошаговый план именно для старта с нуля."
    ),
    "day3_stage_2": (
        "Знакомая ситуация. Обычно причина — неправильная модель или отсутствие системы.\n\n"
        "Мой совет: перестань менять тактики и выстрой одну воронку, которая работает. "
        "На ФЗ именно это мы и делаем — строим систему.\n\n"
        "В предзаписи уже тысячи людей с похожим запросом."
    ),
    "day3_stage_3": (
        "Масштаб — это другая игра. Нужна команда, системы и проверенные воронки.\n\n"
        "Мой совет: делегируй операционку и сфокусируйся на стратегии. "
        "На ФЗ есть отдельный блок для тех, кто уже делает запуски.\n\n"
        "В предзаписи получишь лучшие условия."
    ),
}


@router.callback_query(F.data.startswith("day3_stage_"))
async def on_day3_stage(callback: CallbackQuery):
    user_id = callback.from_user.id
    choice = callback.data
    await log_interaction(user_id, 3, "reaction", choice)
    await update_last_active(user_id)
    await callback.answer()

    response = DAY3_RESPONSES.get(choice, "Спасибо за ответ!")
    from bot.keyboards import predzapis_keyboard
    await callback.message.answer(response, reply_markup=predzapis_keyboard(LINK_PREDZAPIS))


# ==========================================
# ДЕНЬ 5: Реакция на историю Эльвиры
# ==========================================

@router.callback_query(F.data.startswith("day5_react_"))
async def on_day5_reaction(callback: CallbackQuery):
    user_id = callback.from_user.id
    reaction = callback.data.split("_")[-1]  # fire, think, idea
    await log_interaction(user_id, 5, "reaction", reaction)
    await update_last_active(user_id)
    await callback.answer()

    if reaction == "fire":
        await callback.message.answer(
            "Рад, что вдохновляет! Таких историй у моих учеников сотни. "
            "Скоро покажу ещё."
        )
    elif reaction == "think":
        await callback.message.answer(
            "Расскажи, что смущает? Я серьёзно — напиши прямо сюда, отвечу лично."
        )
    elif reaction == "idea":
        await callback.message.answer(
            "Круто, что уже видишь путь! Значит, ты готов к действию. "
            "Скоро покажу конкретные инструменты."
        )


# ==========================================
# ДЕНЬ 6: Чеклист ошибок
# ==========================================

# Store selected errors per user (in-memory, resets on restart)
_user_errors: dict[int, set[str]] = {}


@router.callback_query(F.data.startswith("day6_err_"))
async def on_day6_checklist(callback: CallbackQuery):
    user_id = callback.from_user.id
    error_id = callback.data
    await update_last_active(user_id)

    if error_id == "day6_err_done":
        # Count and respond
        errors = _user_errors.get(user_id, set())
        count = len(errors)
        await log_interaction(user_id, 6, "checklist", f"count={count}")
        await callback.answer()

        if count == 0:
            await callback.message.answer(
                "Ты не отметил ни одной ошибки — либо ты уже эксперт, "
                "либо стоит посмотреть видео внимательнее 😉"
            )
        else:
            await callback.message.answer(
                f"Ты отметил {count} ошибок из 5.\n\n"
                "Хорошая новость: на ФЗ мы разбираем каждую и даём инструменты, "
                "чтобы их убрать.\n\n"
                "Но даже без курса — просто осознание этих ошибок уже экономит деньги."
            )
        # Clear
        _user_errors.pop(user_id, None)
    else:
        # Toggle error selection
        if user_id not in _user_errors:
            _user_errors[user_id] = set()

        if error_id in _user_errors[user_id]:
            _user_errors[user_id].discard(error_id)
            await callback.answer("Убрано ✕")
        else:
            _user_errors[user_id].add(error_id)
            await callback.answer("Отмечено ✓")


# ==========================================
# ДЕНЬ 10: Топ-3 страхов
# ==========================================

DAY10_FEAR_RESPONSES = {
    "day10_fear_1": (
        "«Нет времени» — самый частый страх.\n\n"
        "Гульжан — мама 3 дочек. Лена — учительница на полную ставку. "
        "Большинство учеников ФЗ совмещают с основной работой.\n\n"
        "Формат программы позволяет двигаться в своём темпе. "
        "2-3 часа в день — достаточно для первого запуска."
    ),
    "day10_fear_2": (
        "«Нет денег на старт» — понимаю.\n\n"
        "Запуски не требуют вложений в товар или аренду. "
        "Давид начал с 0 и сделал 230 млн. Первый запуск можно сделать "
        "с минимальным бюджетом или вообще без него.\n\n"
        "На ФЗ есть рассрочка — и она окупается уже с первого запуска."
    ),
    "day10_fear_3": (
        "«Нет экспертности» — не проблема!\n\n"
        "Стань продюсером. Находи экспертов и делай запуски вместе.\n"
        "Эльвира была врачом — заработала 89 млн как продюсер.\n\n"
        "На ФЗ есть даже бот для поиска экспертов и партнёров."
    ),
}


@router.callback_query(F.data.startswith("day10_fear_"))
async def on_day10_fear(callback: CallbackQuery):
    user_id = callback.from_user.id
    fear = callback.data
    await log_interaction(user_id, 10, "reaction", fear)
    await update_last_active(user_id)
    await callback.answer()

    response = DAY10_FEAR_RESPONSES.get(fear, "Спасибо за ответ!")
    await callback.message.answer(response)


# ==========================================
# ДЕНЬ 14: Игра «5 страхов»
# ==========================================

DAY14_FEAR_RESPONSES = {
    "day14_fear_1": (
        "«У меня нет экспертности»\n\n"
        "40% учеников ФЗ начинали как продюсеры — без своей экспертности. "
        "Они находили экспертов через наш бот и делали запуски вместе.\n\n"
        "Эльвира: врач → продюсер → 89 млн за 1,5 года.\n"
        "Давид: ноль опыта → 230 млн за 2 года.\n\n"
        "Экспертность не нужна — нужна система."
    ),
    "day14_fear_2": (
        "«Боюсь, что не окупится»\n\n"
        "Средний первый запуск наших учеников — от 300К до 1 млн.\n"
        "Стоимость участия окупается с первого запуска.\n\n"
        "А если не получится? На ФЗ есть кураторы, которые ведут тебя до результата. "
        "Мы не бросаем."
    ),
    "day14_fear_3": (
        "«У меня нет времени»\n\n"
        "Гульжан — мама 3 дочек, младшей 1 год. Сделала запуск на 6 млн.\n"
        "Формат: 2-3 часа в день в своём темпе.\n\n"
        "Вопрос не «есть ли время», а «на что ты его тратишь». "
        "Один запуск может изменить финансовую ситуацию на годы."
    ),
    "day14_fear_4": (
        "«Вдруг не справлюсь»\n\n"
        "5 000+ учеников прошли ФЗ. Каждый начинал с сомнений.\n\n"
        "На программе: пошаговая система + кураторы + сообщество. "
        "Ты не один — рядом люди, которые проходят тот же путь.\n\n"
        "Не справляются те, кто не начинает."
    ),
    "day14_fear_5": (
        "«Это только для тех, кто с блогом»\n\n"
        "Нет. Продюсеры работают с чужими блогами и экспертами.\n"
        "А если хочешь свой блог — на ФЗ есть модуль по набору аудитории с нуля.\n\n"
        "Один залетевший Reels = 100-300 целевых подписчиков. "
        "С 1000 подписчиков уже можно делать запуск на 1 млн+."
    ),
}


@router.callback_query(F.data.startswith("day14_fear_"))
async def on_day14_fear(callback: CallbackQuery):
    user_id = callback.from_user.id
    fear = callback.data
    await log_interaction(user_id, 14, "reaction", fear)
    await update_last_active(user_id)
    await callback.answer()

    response = DAY14_FEAR_RESPONSES.get(fear, "Спасибо за ответ!")
    from bot.keyboards import predzapis_keyboard
    await callback.message.answer(response, reply_markup=predzapis_keyboard(LINK_PREDZAPIS))


# ==========================================
# РЕТАРГЕТИНГ: реактивация неактивных
# ==========================================

@router.callback_query(F.data == "retarget_schema")
async def on_retarget_schema(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "retarget", "schema")
    await update_last_active(user_id)
    await callback.answer()
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="СМОТРЕТЬ СХЕМУ", url=LINK_SCHEMA)]
    ])
    await callback.message.answer(
        "Держи! Полная схема запуска на 120+ млн ₽ — разбираю каждый этап с цифрами.",
        reply_markup=kb,
    )


@router.callback_query(F.data == "retarget_case")
async def on_retarget_case(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "retarget", "case")
    await update_last_active(user_id)
    await callback.answer()
    await callback.message.answer(
        "Давид: с нуля → 230 млн за 2 года.\n\n"
        "Проходил 2-й поток ФЗ без опыта. Первый запуск — 1 млн. "
        "Через полгода — 20 млн. Ещё через 1,5 года — 230 млн.\n\n"
        "Запуски — это модель, где такое возможно."
    )


@router.callback_query(F.data == "retarget_calc")
async def on_retarget_calc(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "retarget", "calc")
    await update_last_active(user_id)
    await callback.answer()
    await callback.message.answer(
        f"Калькулятор запуска — подставь свои цифры и посмотри, "
        f"сколько можешь заработать:\n\n{LINK_CALCULATOR}"
    )


@router.callback_query(F.data == "retarget_stop")
async def on_retarget_stop(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "retarget", "stop")
    await callback.answer()
    await callback.message.answer(
        "Понял! Скажи, что было бы полезно? "
        "Хочу быть полезным — напиши, что тебе интересно."
    )


# ==========================================
# ДОЖИМ: после предзаписи, не купил
# ==========================================

@router.callback_query(F.data == "dojim_expensive")
async def on_dojim_expensive(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "dojim", "expensive")
    await update_last_active(user_id)
    await callback.answer()
    await callback.message.answer(
        "Понимаю. Есть рассрочка — платёж от 5 000₽/мес.\n\n"
        "При этом средний первый запуск учеников — от 300К. "
        "Программа окупается с первого результата.\n\n"
        "Хочешь — подберу подходящий тариф?"
    )


@router.callback_query(F.data == "dojim_not_fit")
async def on_dojim_not_fit(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "dojim", "not_fit")
    await update_last_active(user_id)
    await callback.answer()
    await callback.message.answer(
        "Расскажи подробнее — что смущает?\n\n"
        "На ФЗ учатся и новички с нуля, и продюсеры с опытом, "
        "и эксперты с блогом. Программа адаптируется под уровень.\n\n"
        "Напиши свою ситуацию — помогу разобраться."
    )


@router.callback_query(F.data == "dojim_no_time")
async def on_dojim_no_time(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "dojim", "no_time")
    await update_last_active(user_id)
    await callback.answer()
    await callback.message.answer(
        "Большинство учеников совмещают ФЗ с основной работой.\n\n"
        "Формат: 2-3 часа в день в своём темпе. Доступ к материалам — "
        "без ограничений по времени.\n\n"
        "Гульжан — мама 3 дочек — нашла время и сделала запуск на 6 млн."
    )


@router.callback_query(F.data == "dojim_thinking")
async def on_dojim_thinking(callback: CallbackQuery):
    user_id = callback.from_user.id
    await log_interaction(user_id, 0, "dojim", "thinking")
    await update_last_active(user_id)
    await callback.answer()
    await callback.message.answer(
        "Окей, понимаю — решение серьёзное.\n\n"
        "Но помни: специальная цена действует ограниченное время. "
        "После закрытия окна цена вырастет минимум на 30%.\n\n"
        "Что поможет тебе решиться? Напиши — помогу."
    )
