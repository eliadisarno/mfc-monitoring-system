import json
import time
try:
    import paho.mqtt.client as mqtt
    HAS_MQTT = True
except ImportError:
    HAS_MQTT = False

class IoTAdapter:

    def __init__(self, broker_address="test.mosquitto.org"):
        self.broker = broker_address
        self.client = None
        self.connected = False
        
    def connect(self):
        if not HAS_MQTT:
            print("[IoT] Libreria paho-mqtt non installata. Modalità Offline.")
            return

        try:
            self.client = mqtt.Client()
            self.client.connect(self.broker, 1883, 60)
            self.client.loop_start() 
            self.connected = True
            print(f"[IoT] Connesso al broker: {self.broker}")
        except Exception as e:
            print(f"[IoT] Errore connessione: {e}")

    def send_telemetry(self, data_dict):
        """Invia dati JSON al cloud"""
        if self.connected and self.client:
            topic = "mfc/telemetry"
            payload = json.dumps(data_dict)
            self.client.publish(topic, payload)
            

    def check_incoming_commands(self):
        """Mock per comandi in ingresso (es. spegnimento remoto)"""
        return [] 