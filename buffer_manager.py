
import json
import os
import logging

BUFFER_FILE = os.path.join(
    os.path.dirname(__file__),
    "telemetry_buffer.json"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class BufferManager:

    def __init__(self):
        if not os.path.exists(BUFFER_FILE):
            with open(BUFFER_FILE, "w") as file:
                json.dump([], file)

    def save_data(self, data):
        try:
            buffer_data = self.get_all_data()
            buffer_data.append(data)

            with open(BUFFER_FILE, "w") as file:
                json.dump(buffer_data, file, indent=4)

            logging.info("Telemetry saved to local buffer")
            return True

        except Exception as error:
            logging.error("Buffer save error: %s", error)
            return False

    def get_all_data(self):
        try:
            with open(BUFFER_FILE, "r") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def remove_data(self, count):
        try:
            buffer_data = self.get_all_data()
            remaining_data = buffer_data[count:]

            with open(BUFFER_FILE, "w") as file:
                json.dump(remaining_data, file, indent=4)

            logging.info("%s buffered records removed", count)

        except Exception as error:
            logging.error("Buffer remove error: %s", error)
