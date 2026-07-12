# database.py (Part 1)

import sqlite3
from pathlib import Path
from contextlib import contextmanager

from config import DATABASE_NAME


class Database:
    def __init__(self):
        Path("data").mkdir(exist_ok=True)

        self.db_path = DATABASE_NAME

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")

        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        with self.connect() as conn:
            cur = conn.cursor()

            # =====================================================
            # USERS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS users(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                telegram_id INTEGER UNIQUE NOT NULL,

                custom_id TEXT UNIQUE NOT NULL,

                username TEXT,

                first_name TEXT,

                email TEXT UNIQUE NOT NULL,

                password TEXT NOT NULL,

                vip INTEGER DEFAULT 0,

                tos_accepted INTEGER DEFAULT 0,

                referral_code TEXT,

                referred_by TEXT,

                referral_count INTEGER DEFAULT 0,

                referral_rewards INTEGER DEFAULT 0,

                date_joined TEXT,

                last_login TEXT,

                previous_login TEXT,

                login_count INTEGER DEFAULT 0

            )
            """)

            # =====================================================
            # ADMINS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS admins(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                telegram_id INTEGER UNIQUE,

                role TEXT,

                active INTEGER DEFAULT 1,

                added_date TEXT

            )
            """)

            # =====================================================
            # ACCOUNT LOGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS account_logs(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                log_id TEXT UNIQUE,

                category TEXT,

                description TEXT,

                email TEXT,

                password TEXT,

                status TEXT DEFAULT 'available',

                uploaded_by INTEGER,

                upload_date TEXT

            )
            """)

            # =====================================================
            # RESERVATIONS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS reservations(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                log_id TEXT,

                category TEXT,

                reserved_time TEXT,

                expires_at TEXT,

                status TEXT

            )
            """)

            # =====================================================
            # CLAIM HISTORY
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS claim_history(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                category TEXT,

                log_id TEXT,

                status TEXT,

                claim_date TEXT

            )
            """)

            # =====================================================
            # SOLD LOGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS sold_logs(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                log_id TEXT,

                user_id INTEGER,

                sold_date TEXT

            )
            """)

            # =====================================================
            # FAILED LOGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS failed_logs(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                log_id TEXT,

                user_id INTEGER,

                reason TEXT,

                failed_date TEXT

            )
            """)

# database.py (Part 2)

            # =====================================================
            # ARCHIVED LOGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS archived_logs(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                log_id TEXT,

                category TEXT,

                email TEXT,

                password TEXT,

                archived_date TEXT

            )
            """)

            # =====================================================
            # FAVORITES
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS favorites(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                category TEXT

            )
            """)

            # =====================================================
            # PINNED CATEGORY
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS pinned_categories(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER UNIQUE,

                category TEXT

            )
            """)

            # =====================================================
            # NOTIFICATIONS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS notifications(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                announcements INTEGER DEFAULT 1,

                restock INTEGER DEFAULT 1,

                updates INTEGER DEFAULT 1,

                reminder INTEGER DEFAULT 1

            )
            """)

            # =====================================================
            # ANNOUNCEMENTS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS announcements(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                title TEXT,

                message TEXT,

                created_at TEXT,

                active INTEGER DEFAULT 1

            )
            """)

            # =====================================================
            # BOT UPDATES
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS bot_updates(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                message TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # COMPLAINTS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS complaints(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                subject TEXT,

                message TEXT,

                status TEXT DEFAULT 'Pending',

                created_at TEXT

            )
            """)

            # =====================================================
            # COMPLAINT ATTACHMENTS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS complaint_attachments(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                complaint_id INTEGER,

                file_id TEXT,

                file_type TEXT

            )
            """)

            # =====================================================
            # FEEDBACK
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS feedback(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                rating INTEGER,

                message TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # REVIEWS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS reviews(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                custom_id TEXT,

                category TEXT,

                rating INTEGER,

                review TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # CATEGORY REQUESTS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS category_requests(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                category TEXT,

                created_at TEXT

            )
            """)

# database.py (Part 3)

            # =====================================================
            # SETTINGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS settings(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                bot_name TEXT,

                support_link TEXT,

                telegram_contact TEXT,

                welcome_banner TEXT,

                admin_password TEXT,

                current_theme TEXT,

                maintenance_mode INTEGER DEFAULT 0,

                updated_at TEXT

            )
            """)

            # =====================================================
            # THEMES
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS themes(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT UNIQUE,

                banner TEXT,

                icons TEXT,

                buttons TEXT,

                emojis TEXT,

                announcement_style TEXT,

                enabled INTEGER DEFAULT 1

            )
            """)

            # =====================================================
            # LOGIN HISTORY
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS login_history(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                login_time TEXT,

                ip_address TEXT,

                device TEXT,

                successful INTEGER DEFAULT 1

            )
            """)

            # =====================================================
            # USER SESSIONS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                session_token TEXT UNIQUE,

                login_time TEXT,

                last_activity TEXT,

                active INTEGER DEFAULT 1

            )
            """)

            # =====================================================
            # BANNED USERS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS banned_users(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                telegram_id INTEGER,

                reason TEXT,

                banned_by INTEGER,

                ban_type TEXT,

                expires_at TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # INBOX
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS inbox_messages(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                sender_id INTEGER,

                receiver_id INTEGER,

                message TEXT,

                is_read INTEGER DEFAULT 0,

                sent_at TEXT

            )
            """)

            # =====================================================
            # VERIFICATION CODES
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS verification_codes(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                telegram_id INTEGER,

                code TEXT,

                purpose TEXT,

                expires_at TEXT,

                used INTEGER DEFAULT 0

            )
            """)

            # =====================================================
            # ADMIN VERIFICATION
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS admin_verification_codes(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                telegram_id INTEGER,

                code TEXT,

                expires_at TEXT,

                used INTEGER DEFAULT 0,

                created_at TEXT

            )
            """)

            # =====================================================
            # RECOVERY REQUESTS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS recovery_requests(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                method TEXT,

                status TEXT,

                requested_at TEXT,

                processed_at TEXT

            )
            """)


# database.py (Part 4)

            # =====================================================
            # RECOVERY LOGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS recovery_logs(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                request_id INTEGER,

                action TEXT,

                admin_id INTEGER,

                action_date TEXT

            )
            """)

            # =====================================================
            # STOCK ALERTS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS stock_alerts(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                category TEXT,

                notified INTEGER DEFAULT 0,

                created_at TEXT

            )
            """)

            # =====================================================
            # AI SUPPORT LOGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS ai_support_logs(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                question TEXT,

                answer TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # ADMIN NOTES
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS admin_notes(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                admin_id INTEGER,

                note TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # ADMIN ACTIVITY LOGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS admin_activity_logs(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                admin_id INTEGER,

                activity TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # EXPORTED FILES
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS exported_files(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                filename TEXT,

                file_type TEXT,

                exported_by INTEGER,

                exported_at TEXT

            )
            """)

            # =====================================================
            # BACKUPS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS backups(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                filename TEXT,

                backup_type TEXT,

                created_at TEXT

            )
            """)

            # =====================================================
            # CATEGORY RATINGS
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS category_ratings(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER,

                category TEXT,

                rating INTEGER,

                created_at TEXT

            )
            """)

            # =====================================================
            # DYNAMIC CATEGORIES
            # =====================================================

            cur.execute("""
            CREATE TABLE IF NOT EXISTS categories(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT UNIQUE,

                description TEXT,

                image TEXT,

                premium INTEGER DEFAULT 0,

                featured INTEGER DEFAULT 0,

                hidden INTEGER DEFAULT 0,

                created_at TEXT

            )
            """)

            # =====================================================
            # INDEXES
            # =====================================================

            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"
            )

            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_users_telegram ON users(telegram_id)"
            )

            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_logs_category ON account_logs(category)"
            )

            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_logs_status ON account_logs(status)"
            )

            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_claim_user ON claim_history(user_id)"
            )

            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_session_user ON user_sessions(user_id)"
            )

            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_reservation_log ON reservations(log_id)"
            )

            print("SQLite database initialized successfully.")
