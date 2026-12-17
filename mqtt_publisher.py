
import json
import logging
import paho.mqtt.client as mqtt

BROKER_HOST = "localhost"
BROKER_PORT = 1883

MQTT_TOPIC = "iiot/edge/machine/telemetry"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class MQTTPublisher:

    def __init__(self):

        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id="IIOT_EDGE_AGENT"
        )

        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect

    def on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            logging.info("Connected to MQTT Broker")
        else:
            logging.error("MQTT connection failed: %s", reason_code)

    def on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties):
        logging.info("MQTT disconnected: %s", reason_code)

    def connect(self):

        try:
            self.client.connect(
                BROKER_HOST,
                BROKER_PORT,
                keepalive=60
            )

            self.client.loop_start()
            return True

        except Exception as error:
            logging.error("MQTT Error: %s", error)
            return False

    def publish(self, data):

        if not self.client.is_connected():
            logging.warning("MQTT broker not connected")
            return False

        payload = json.dumps(data)

        result = self.client.publish(
            MQTT_TOPIC,
            payload,
            qos=1
        )

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            logging.info("Telemetry published: %s", payload)
            return True

        logging.error("Publish failed")
        return False

    def disconnect(self):

        self.client.loop_stop()
        self.client.disconnect()
