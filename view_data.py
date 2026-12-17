
import sqlite3
import os

DB_FILE = os.path.join(
    os.path.dirname(__file__),
    "iiot_telemetry.db"
)

connection = sqlite3.connect(DB_FILE)
cursor = connection.cursor()

cursor.execute("""
    SELECT * FROM telemetry
    ORDER BY id DESC
    LIMIT 10
""")

records = cursor.fetchall()

print("\n========== IIoT TELEMETRY DATABASE ==========")

if records:
    for record in records:
        print("\nRecord ID     :", record[0])
        print("Device ID     :", record[1])
        print("Machine State :", record[2])
        print("Cycle Count   :", record[3])
        print("Temperature   :", record[4], "°C")
        print("Timestamp     :", record[5])
else:
    print("No telemetry records found.")

print("\n=============================================")

connection.close()
