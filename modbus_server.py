
import time
import random
import struct
import threading

from pymodbus.server import StartTcpServer
from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusSlaveContext,
    ModbusServerContext
)

# Modbus register setup
store = ModbusSlaveContext(
    hr=ModbusSequentialDataBlock(0, [0] * 10)
)

context = ModbusServerContext(
    slaves=store,
    single=True
)

# Machine data
machine_state = 0
cycle_count = 0
temperature = 68.5


def update_machine_data():
    global machine_state, cycle_count, temperature

    last_update_time = time.monotonic()

    while True:

        current_time = time.monotonic()

        # Both Machine State and Cycle Count update every 2 seconds
        if current_time - last_update_time >= 2:

            # Toggle Machine State
            machine_state = 1 - machine_state

            # Increment Cycle Count
            cycle_count += 1

            # Generate temperature
            temperature = round(
                random.uniform(68.5, 85.2), 2
            )

            # Convert float into two 16-bit registers
            float_bytes = struct.pack(">f", temperature)
            high_word, low_word = struct.unpack(">HH", float_bytes)

            # Update all Modbus holding registers
            context[0].setValues(
                3,
                0,
                [
                    machine_state,
                    cycle_count & 0xFFFF,
                    high_word,
                    low_word
                ]
            )

            last_update_time = current_time

            # Display output
            print("\n--------------------------------")
            print("       MACHINE TELEMETRY")
            print("--------------------------------")
            print(
                "Machine State :",
                "Running" if machine_state else "Idle"
            )
            print("Cycle Count   :", cycle_count)
            print("Temperature   :", temperature, "°C")
            print("--------------------------------")

        time.sleep(0.1)


if __name__ == "__main__":

    thread = threading.Thread(
        target=update_machine_data,
        daemon=True
    )

    thread.start()

    print("Modbus Slave Simulator Starting...")
    print("IP Address: 127.0.0.1")
    print("Port: 5020")
    print("Protocol: Modbus TCP")
    print("Update Interval: 2 Seconds")

    StartTcpServer(
        context=context,
        address=("127.0.0.1", 5020)
    )
