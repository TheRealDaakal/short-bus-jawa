import logging

from services.database import get_connection

log = logging.getLogger(__name__)


def set_user_timezone(user_id: int, tz_name: str) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO user_settings (user_id, timezone)
            VALUES (?, ?)
            ON CONFLICT (user_id) DO UPDATE SET timezone = excluded.timezone
        """, (user_id, tz_name))

    log.info("user=%s timezone set to %s", user_id, tz_name)


def get_user_timezone(user_id: int) -> str | None:
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT timezone
            FROM user_settings
            WHERE user_id = ?
        """, (user_id,))

        row = cursor.fetchone()

    return row[0] if row else None


def set_dm_reminders(user_id: int, enabled: bool) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO user_settings (user_id, dm_reminders)
            VALUES (?, ?)
            ON CONFLICT (user_id) DO UPDATE SET dm_reminders = excluded.dm_reminders
        """, (user_id, int(enabled)))

    log.info("user=%s dm_reminders set to %s", user_id, enabled)


def get_dm_reminders(user_id: int) -> bool:
    """Raid reminder DMs are on unless the user has opted out."""

    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT dm_reminders
            FROM user_settings
            WHERE user_id = ?
        """, (user_id,))

        row = cursor.fetchone()

    if row is None or row[0] is None:
        return True

    return bool(row[0])
