from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def build_keyboard(buttons: list[dict]) -> InlineKeyboardMarkup | None:
    """Build InlineKeyboardMarkup from URL button definitions."""
    if not buttons:
        return None
    keyboard = []
    for btn in buttons:
        keyboard.append([InlineKeyboardButton(text=btn["text"], url=btn["url"])])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def build_callback_keyboard(buttons: list[dict]) -> InlineKeyboardMarkup | None:
    """Build InlineKeyboardMarkup from callback button definitions."""
    if not buttons:
        return None
    keyboard = []
    for btn in buttons:
        keyboard.append(
            [InlineKeyboardButton(text=btn["text"], callback_data=btn["callback_data"])]
        )
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def build_mixed_keyboard(
    url_buttons: list[dict] = None,
    callback_buttons: list[dict] = None,
) -> InlineKeyboardMarkup | None:
    """Build keyboard with both URL and callback buttons."""
    keyboard = []
    if callback_buttons:
        for btn in callback_buttons:
            keyboard.append(
                [InlineKeyboardButton(text=btn["text"], callback_data=btn["callback_data"])]
            )
    if url_buttons:
        for btn in url_buttons:
            keyboard.append(
                [InlineKeyboardButton(text=btn["text"], url=btn["url"])]
            )
    return InlineKeyboardMarkup(inline_keyboard=keyboard) if keyboard else None


# === QUIZ KEYBOARDS ===

def quiz_q1_keyboard() -> InlineKeyboardMarkup:
    """Кто ты сейчас?"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="A) Хочу начать зарабатывать в онлайне",
            callback_data="quiz_q1_a"
        )],
        [InlineKeyboardButton(
            text="B) Эксперт / блогер, хочу запустить курс",
            callback_data="quiz_q1_b"
        )],
        [InlineKeyboardButton(
            text="C) Продюсер, хочу масштабироваться",
            callback_data="quiz_q1_c"
        )],
    ])


def quiz_q2_keyboard() -> InlineKeyboardMarkup:
    """Какой у тебя текущий доход в онлайне?"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="A) Пока 0 — только начинаю",
            callback_data="quiz_q2_a"
        )],
        [InlineKeyboardButton(
            text="B) До 300 000 ₽/мес",
            callback_data="quiz_q2_b"
        )],
        [InlineKeyboardButton(
            text="C) 300 000+ ₽/мес",
            callback_data="quiz_q2_c"
        )],
    ])


def quiz_q3_keyboard() -> InlineKeyboardMarkup:
    """Что для тебя сейчас важнее всего?"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="A) Понять, с чего начать",
            callback_data="quiz_q3_a"
        )],
        [InlineKeyboardButton(
            text="B) Сделать первый/следующий запуск",
            callback_data="quiz_q3_b"
        )],
        [InlineKeyboardButton(
            text="C) Масштабировать запуски до 10+ млн",
            callback_data="quiz_q3_c"
        )],
    ])


# === DAY INTERACTION KEYBOARDS ===

def day2_model_keyboard() -> InlineKeyboardMarkup:
    """День 2: Какая модель у тебя?"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 — Пока думаю, с чего начать", callback_data="day2_model_1")],
        [InlineKeyboardButton(text="2 — Фриланс / услуги", callback_data="day2_model_2")],
        [InlineKeyboardButton(text="3 — Товарка (WB, Ozon)", callback_data="day2_model_3")],
        [InlineKeyboardButton(text="4 — Уже делаю запуски", callback_data="day2_model_4")],
    ])


def day3_stage_keyboard() -> InlineKeyboardMarkup:
    """День 3: На каком ты этапе?"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 — Ещё на нуле", callback_data="day3_stage_1")],
        [InlineKeyboardButton(text="2 — Зарабатываю, но застрял", callback_data="day3_stage_2")],
        [InlineKeyboardButton(text="3 — Есть запуски, хочу масштаб", callback_data="day3_stage_3")],
    ])


def day5_reaction_keyboard() -> InlineKeyboardMarkup:
    """День 5: Реакция на историю Эльвиры."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔥 Вдохновляет", callback_data="day5_react_fire"),
            InlineKeyboardButton(text="🤔 Есть сомнения", callback_data="day5_react_think"),
            InlineKeyboardButton(text="💡 Понимаю как", callback_data="day5_react_idea"),
        ],
    ])


def day6_checklist_keyboard() -> InlineKeyboardMarkup:
    """День 6: Чеклист ошибок (мультивыбор)."""
    errors = [
        ("Перфекционизм на старте", "day6_err_1"),
        ("Много текста в сторис", "day6_err_2"),
        ("Низкий чек на продукт", "day6_err_3"),
        ("Нет контент-стратегии", "day6_err_4"),
        ("Не закрываю возражения", "day6_err_5"),
        ("✅ Готово — посчитать", "day6_err_done"),
    ]
    keyboard = []
    for text, data in errors:
        keyboard.append([InlineKeyboardButton(text=text, callback_data=data)])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def day10_fears_keyboard() -> InlineKeyboardMarkup:
    """День 10: Топ-3 страхов."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 — Нет времени", callback_data="day10_fear_1")],
        [InlineKeyboardButton(text="2 — Нет денег на старт", callback_data="day10_fear_2")],
        [InlineKeyboardButton(text="3 — Нет экспертности", callback_data="day10_fear_3")],
    ])


def day14_fears_game_keyboard() -> InlineKeyboardMarkup:
    """День 14: Игра «5 страхов»."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="У меня нет экспертности", callback_data="day14_fear_1")],
        [InlineKeyboardButton(text="Боюсь, что не окупится", callback_data="day14_fear_2")],
        [InlineKeyboardButton(text="У меня нет времени", callback_data="day14_fear_3")],
        [InlineKeyboardButton(text="Вдруг не справлюсь", callback_data="day14_fear_4")],
        [InlineKeyboardButton(text="Это только для тех, кто с блогом", callback_data="day14_fear_5")],
    ])


def retarget_keyboard() -> InlineKeyboardMarkup:
    """Кнопки реактивации неактивных."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Схему запуска на 120 млн", callback_data="retarget_schema")],
        [InlineKeyboardButton(text="Кейс роста с 0 до 230 млн", callback_data="retarget_case")],
        [InlineKeyboardButton(text="Калькулятор запуска", callback_data="retarget_calc")],
        [InlineKeyboardButton(text="Мне всё неактуально", callback_data="retarget_stop")],
    ])


def retarget_not_purchased_keyboard() -> InlineKeyboardMarkup:
    """Дожим: почему не купил."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Дорого", callback_data="dojim_expensive")],
        [InlineKeyboardButton(text="Не уверен, что подойдёт", callback_data="dojim_not_fit")],
        [InlineKeyboardButton(text="Нет времени", callback_data="dojim_no_time")],
        [InlineKeyboardButton(text="Ещё думаю", callback_data="dojim_thinking")],
    ])


def predzapis_keyboard(url: str) -> InlineKeyboardMarkup:
    """Кнопка предзаписи."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="ВСТУПИТЬ В ПРЕДЗАПИСЬ", url=url)]
    ])
