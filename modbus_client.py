
import time
import struct
import logging

from pymodbus.client import ModbusTcpClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5020
SLAVE_ID = 1


def read_machine_data():

    client = ModbusTcpClient(
        SERVER_HOST,
        port=SERVER_PORT,
        timeout=3
    )

    try:
        if not client.connect():
            logging.error("Modbus Server connection failed")
            return None

        # Read four holding registers
        result = client.read_holding_registers(
            address=0,
            count=4,
            slave=SLAVE_ID
        )

        if result.isError():
            logging.error("Modbus register read failed")
            return None

        registers = result.registers

        machine_state = registers[0]
        cycle_count = registers[1]

        # Decode temperature (Float32)
        raw_bytes = struct.pack(
            ">HH",
            registers[2],
            registers[3]
        )

        temperature = struct.unpack(
            ">f",
            raw_bytes
        )[0]

        data = {
            "device_id": "EDGE-SIM-01",
            "machine_state": (
                "Running" if machine_state else "Idle"
            ),
            "cycle_count": cycle_count,
            "temperature": round(temperature, 2),
            "timestamp": time.time()
        }

        return data

    except Exception as error:
        logging.error("Error: %s", error)
        return None

    finally:
        client.close()


if __name__ == "__main__":

    print("IIoT EDGE AGENT STARTED")
    print("Modbus Server:", SERVER_HOST, SERVER_PORT)

    while True:

        machine_data = read_machine_data()

        if machine_data:

            print("\n--------------------------------")
            print("          EDGE AGENT DATA")
            print("--------------------------------")
            print("Device ID     :", machine_data["device_id"])
            print("Machine State :", machine_data["machine_state"])
            print("Cycle Count   :", machine_data["cycle_count"])
            print("Temperature   :", machine_data["temperature"], "°C")
            print("--------------------------------")

        time.sleep(2)
