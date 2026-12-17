
import sqlite3
import logging
import os
from datetime import datetime

DB_FILE = os.path.join(
    os.path.dirname(__file__),
    "iiot_telemetry.db"
)


class DatabaseManager:

    def __init__(self):
        self.create_table()

    def create_table(self):

        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT,
                machine_state TEXT,
                cycle_count INTEGER,
                temperature REAL,
                timestamp REAL,
                date_time TEXT
            )
        """)

        # Existing database-ku date_time column add pannum
        cursor.execute("PRAGMA table_info(telemetry)")
        columns = [row[1] for row in cursor.fetchall()]

        if "date_time" not in columns:
            cursor.execute("""
                ALTER TABLE telemetry
                ADD COLUMN date_time TEXT
            """)

        connection.commit()
        connection.close()

        logging.info("Database table ready")

    def save_data(self, data):

        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()

        current_date_time = datetime.now().strftime(
            "%d-%m-%Y %I:%M:%S %p"
        )

        cursor.execute("""
            INSERT INTO telemetry (
                device_id,
                machine_state,
                cycle_count,
                temperature,
                timestamp,
                date_time
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["device_id"],
            data["machine_state"],
            data["cycle_count"],
            data["temperature"],
            data["timestamp"],
            current_date_time
        ))

        connection.commit()
        connection.close()

        logging.info(
            "Telemetry saved | Cycle Count: %s | Date & Time: %s",
            data["cycle_count"],
            current_date_time
        )

        return True

    # RESET ALL DATABASE RECORDS
    def clear_all_data(self):

        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()

        cursor.execute("DELETE FROM telemetry")

        # Record ID fresh-ah start aagum
        cursor.execute(
            "DELETE FROM sqlite_sequence WHERE name='telemetry'"
        )

        connection.commit()
        connection.close()

        logging.info("All old telemetry records deleted")

        return True
