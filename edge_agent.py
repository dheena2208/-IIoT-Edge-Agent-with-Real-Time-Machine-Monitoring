
import time
import logging
import sys
import os

from modbus_client import read_machine_data
from mqtt_publisher import MQTTPublisher
from buffer_manager import BufferManager

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from database.db_manager import DatabaseManager


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def flush_buffer(mqtt_publisher, buffer_manager):

    while mqtt_publisher.client.is_connected():

        pending_data = buffer_manager.get_all_data()

        if not pending_data:
            break

        data = pending_data[0]

        if mqtt_publisher.publish(data):
            buffer_manager.remove_data(1)
            logging.info("Buffered telemetry published")
        else:
            logging.warning("Buffer publishing failed")
            break


def main():

    print("================================")
    print("       IIoT EDGE AGENT")
    print("================================")

    mqtt_publisher = MQTTPublisher()
    buffer_manager = BufferManager()
    db_manager = DatabaseManager()

    if not mqtt_publisher.connect():
        logging.error("MQTT connection failed")

    logging.info("Edge Agent Started Successfully")

    try:
        while True:

            machine_data = read_machine_data()

            if machine_data:

                print("\n--------------------------------")
                print("       MACHINE TELEMETRY")
                print("--------------------------------")
                print("Device ID     :", machine_data["device_id"])
                print("Machine State :", machine_data["machine_state"])
                print("Cycle Count   :", machine_data["cycle_count"])
                print("Temperature   :", machine_data["temperature"], "°C")
                print("--------------------------------")

                # Save telemetry in SQLite database
                db_manager.save_data(machine_data)

                # MQTT and local buffer handling
                if buffer_manager.get_all_data():
                    buffer_manager.save_data(machine_data)

                elif not mqtt_publisher.publish(machine_data):
                    buffer_manager.save_data(machine_data)

            else:
                logging.warning("No Modbus data received")

            flush_buffer(mqtt_publisher, buffer_manager)

            time.sleep(2)

    except KeyboardInterrupt:
        logging.info("Edge Agent Stopping...")

    finally:
        mqtt_publisher.disconnect()
        logging.info("Edge Agent Stopped")


if __name__ == "__main__":
    main()
