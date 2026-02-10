import aiosqlite
from datetime import datetime, timedelta

from bot.config import DB_PATH, RETARGET_AFTER_DAYS


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                start_date DATETIME NOT NULL,
                current_day INTEGER DEFAULT 0,
                is_active BOOLEAN DEFAULT 1,
                segment TEXT DEFAULT NULL,
                quiz_step INTEGER DEFAULT 0,
                quiz_q1 TEXT DEFAULT NULL,
                quiz_q2 TEXT DEFAULT NULL,
                quiz_q3 TEXT DEFAULT NULL,
                last_active DATETIME,
                in_predzapis BOOLEAN DEFAULT 0,
                purchased BOOLEAN DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                day INTEGER,
                action TEXT,
                value TEXT,
                created_at DATETIME
            )
        """)
        await db.commit()

        # Migrate existing table if needed (add new columns)
        try:
            await db.execute("SELECT segment FROM users LIMIT 1")
        except Exception:
            for col, default in [
                ("segment", "NULL"),
                ("quiz_step", "0"),
                ("quiz_q1", "NULL"),
                ("quiz_q2", "NULL"),
                ("quiz_q3", "NULL"),
                ("last_active", "NULL"),
                ("in_predzapis", "0"),
                ("purchased", "0"),
            ]:
                try:
                    await db.execute(
                        f"ALTER TABLE users ADD COLUMN {col} DEFAULT {default}"
                    )
                except Exception:
                    pass
            await db.commit()


async def add_user(user_id: int) -> bool:
    """Add user to DB. Returns True if new user, False if already exists."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT user_id FROM users WHERE user_id = ?", (user_id,)
        )
        existing = await cursor.fetchone()
        if existing:
            return False
        now = datetime.now().isoformat()
        await db.execute(
            "INSERT INTO users (user_id, start_date, current_day, is_active, quiz_step, last_active) "
            "VALUES (?, ?, 0, 1, 0, ?)",
            (user_id, now, now),
        )
        await db.commit()
        return True


async def get_active_users():
    """Get all active users with their current day."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT user_id, start_date, current_day, segment FROM users WHERE is_active = 1 AND current_day > 0"
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def update_user_day(user_id: int, new_day: int):
    """Update user's current day."""
    from bot.config import TOTAL_DAYS

    async with aiosqlite.connect(DB_PATH) as db:
        if new_day > TOTAL_DAYS:
            await db.execute(
                "UPDATE users SET is_active = 0, current_day = ? WHERE user_id = ?",
                (new_day, user_id),
            )
        else:
            await db.execute(
                "UPDATE users SET current_day = ? WHERE user_id = ?",
                (new_day, user_id),
            )
        await db.commit()


async def deactivate_user(user_id: int):
    """Deactivate user (e.g. if they blocked the bot)."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET is_active = 0 WHERE user_id = ?", (user_id,)
        )
        await db.commit()


async def update_quiz_answer(user_id: int, step: int, answer: str):
    """Save a quiz answer and advance quiz step."""
    col = f"quiz_q{step}"
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"UPDATE users SET {col} = ?, quiz_step = ? WHERE user_id = ?",
            (answer, step, user_id),
        )
        await db.commit()


def determine_segment(q1: str, q2: str, q3: str) -> str:
    """Determine segment based on quiz answers. Priority: question 1."""
    scores = {"a": 0, "b": 0, "c": 0}
    for ans in [q1, q2, q3]:
        if ans and ans.lower() in scores:
            scores[ans.lower()] += 1

    # Priority by question 1 for mixed answers
    if q1 and q1.lower() in scores:
        primary = q1.lower()
    else:
        primary = max(scores, key=scores.get)

    if primary == "a":
        return "newbie"
    elif primary == "b":
        return "middle"
    else:
        return "advanced"


async def complete_quiz(user_id: int) -> str:
    """Determine segment and start day 1."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT quiz_q1, quiz_q2, quiz_q3 FROM users WHERE user_id = ?",
            (user_id,),
        )
        row = await cursor.fetchone()
        if not row:
            return "newbie"

        segment = determine_segment(row["quiz_q1"], row["quiz_q2"], row["quiz_q3"])

        now = datetime.now().isoformat()
        await db.execute(
            "UPDATE users SET segment = ?, current_day = 1, quiz_step = 3, start_date = ?, last_active = ? WHERE user_id = ?",
            (segment, now, now, user_id),
        )
        await db.commit()
        return segment


async def get_segment(user_id: int) -> str | None:
    """Get user's segment."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT segment FROM users WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else None


async def get_quiz_step(user_id: int) -> int:
    """Get user's current quiz step."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT quiz_step FROM users WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else 0


async def get_user_day(user_id: int) -> int:
    """Get user's current day."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT current_day FROM users WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else 0


async def log_interaction(user_id: int, day: int, action: str, value: str = ""):
    """Log user interaction."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO interactions (user_id, day, action, value, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, day, action, value, datetime.now().isoformat()),
        )
        await db.commit()


async def get_inactive_users(days: int = None):
    """Get users who haven't been active for N+ days."""
    if days is None:
        days = RETARGET_AFTER_DAYS
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT user_id, current_day, segment FROM users "
            "WHERE is_active = 1 AND current_day > 0 AND last_active < ?",
            (cutoff,),
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def update_last_active(user_id: int):
    """Update user's last active timestamp."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET last_active = ? WHERE user_id = ?",
            (datetime.now().isoformat(), user_id),
        )
        await db.commit()


async def set_in_predzapis(user_id: int):
    """Mark user as joined predzapis."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET in_predzapis = 1 WHERE user_id = ?", (user_id,)
        )
        await db.commit()


async def set_purchased(user_id: int):
    """Mark user as purchased."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET purchased = 1 WHERE user_id = ?", (user_id,)
        )
        await db.commit()


async def get_users_not_purchased_after_predzapis():
    """Get users who are in predzapis but haven't purchased (for dojim after day 15)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT user_id, segment FROM users "
            "WHERE in_predzapis = 1 AND purchased = 0 AND current_day > 15"
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
