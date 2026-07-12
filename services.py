# services.py

import sqlite3
from datetime import datetime

from database import Database

db = Database()


# ==========================================================
# USER SERVICE
# ==========================================================

class UserService:

    @staticmethod
    def get_user(telegram_id):

        with db.connect() as conn:

            return conn.execute(
                """
                SELECT *
                FROM users
                WHERE telegram_id=?
                """,
                (telegram_id,)
            ).fetchone()

    @staticmethod
    def get_user_by_custom_id(custom_id):

        with db.connect() as conn:

            return conn.execute(
                """
                SELECT *
                FROM users
                WHERE custom_id=?
                """,
                (custom_id,)
            ).fetchone()

    @staticmethod
    def is_admin(telegram_id):

        with db.connect() as conn:

            row = conn.execute(
                """
                SELECT *
                FROM admins
                WHERE telegram_id=?
                AND active=1
                """,
                (telegram_id,)
            ).fetchone()

        return row is not None


# ==========================================================
# LOG SERVICE
# ==========================================================

class LogService:

    @staticmethod
    def available_stock(category):

        with db.connect() as conn:

            row = conn.execute(
                """
                SELECT COUNT(*) total
                FROM account_logs
                WHERE category=?
                AND status='available'
                """,
                (category,)
            ).fetchone()

        return row["total"]

    @staticmethod
    def reserve_log(category):

        with db.connect() as conn:

            conn.execute("BEGIN IMMEDIATE")

            log = conn.execute(
                """
                SELECT *
                FROM account_logs
                WHERE category=?
                AND status='available'
                LIMIT 1
                """,
                (category,)
            ).fetchone()

            if log is None:
                return None

            conn.execute(
                """
                UPDATE account_logs
                SET status='reserved'
                WHERE id=?
                """,
                (log["id"],)
            )

            return log

    @staticmethod
    def mark_sold(log_id):

        with db.connect() as conn:

            conn.execute(
                """
                UPDATE account_logs
                SET status='sold'
                WHERE log_id=?
                """,
                (log_id,)
            )

    @staticmethod
    def mark_failed(log_id):

        with db.connect() as conn:

            conn.execute(
                """
                UPDATE account_logs
                SET status='failed'
                WHERE log_id=?
                """,
                (log_id,)
            )


# ==========================================================
# ANNOUNCEMENTS
# ==========================================================

class AnnouncementService:

    @staticmethod
    def current():

        with db.connect() as conn:

            return conn.execute(
                """
                SELECT *
                FROM announcements
                WHERE active=1
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()


# ==========================================================
# UPDATE SERVICE
# ==========================================================

class UpdateService:

    @staticmethod
    def latest():

        with db.connect() as conn:

            return conn.execute(
                """
                SELECT *
                FROM bot_updates
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()


# ==========================================================
# BACKUP SERVICE
# ==========================================================

class BackupService:

    @staticmethod
    def list_backups():

        with db.connect() as conn:

            return conn.execute(
                """
                SELECT *
                FROM backups
                ORDER BY id DESC
                """
            ).fetchall()


# ==========================================================
# STATISTICS
# ==========================================================

class StatisticsService:

    @staticmethod
    def totals():

        with db.connect() as conn:

            users = conn.execute(
                "SELECT COUNT(*) total FROM users"
            ).fetchone()["total"]

            logs = conn.execute(
                "SELECT COUNT(*) total FROM account_logs"
            ).fetchone()["total"]

            sold = conn.execute(
                "SELECT COUNT(*) total FROM sold_logs"
            ).fetchone()["total"]

            failed = conn.execute(
                "SELECT COUNT(*) total FROM failed_logs"
            ).fetchone()["total"]

        return {
            "users": users,
            "logs": logs,
            "sold": sold,
            "failed": failed
        }


# ==========================================================
# ACTIVITY LOG
# ==========================================================

class ActivityService:

    @staticmethod
    def log(admin_id, activity):

        with db.connect() as conn:

            conn.execute(
                """
                INSERT INTO admin_activity_logs(

                    admin_id,
                    activity,
                    created_at

                )

                VALUES(

                    ?,
                    ?,
                    datetime('now')

                )
                """,
                (
                    admin_id,
                    activity
                )
            )