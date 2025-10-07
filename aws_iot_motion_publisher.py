import json
import time
import sys
from datetime import datetime, timezone

import RPi.GPIO as GPIO
from AWSIoTPythonSDK.MQTTLib import AWSIoTMQTTClient

# ==============================
# Configuration
# ==============================
with open("config.json") as f:
    cfg = json.load(f)

AWS_ENDPOINT     = cfg["aws_endpoint"]
ROOT_CA_PATH     = cfg["root_ca_path"]
CERT_PATH        = cfg["cert_path"]
PRIVATE_KEY_PATH = cfg["private_key_path"]
CLIENT_ID        = cfg["client_id"]
TOPIC            = cfg["topic"]

# GPIO uses physical pin numbers with BOARD mode
GPIO.setmode(GPIO.BOARD)
PIR_PIN = 8
GPIO.setup(PIR_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

LED_PIN = 3  # Optional: LED indicator pin
GPIO.setup(LED_PIN, GPIO.OUT)
GPIO.output(LED_PIN, GPIO.LOW)

# ==============================
# AWS IoT MQTT setup
# ==============================
mqtt = AWSIoTMQTTClient(CLIENT_ID)
mqtt.configureEndpoint(AWS_ENDPOINT, 8883)
mqtt.configureCredentials(ROOT_CA_PATH, PRIVATE_KEY_PATH, CERT_PATH)

# ==============================
# Helpers
# ==============================
def now_iso():
    return datetime.now(timezone.utc).isoformat()

def publish_motion():
    payload = {
        "device_id": CLIENT_ID,
        "timestamp": now_iso(),
        "motion_status": True
    }
    mqtt.publish(TOPIC, json.dumps(payload), 0)
    print(f"Message Published to {TOPIC}: {payload}")

def cleanup_and_exit():
    try:
        GPIO.cleanup()
    except Exception:
        pass
    try:
        mqtt.disconnect()
    except Exception:
        pass
    print("Clean exit.")
    sys.exit(0)

# ==============================
# Main
# ==============================
def main():
    print("Connecting to AWS IoT...")
    mqtt.connect()
    print("Connected.")

    GPIO.setup(PIR_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    try:
        while True:
            GPIO.output(LED_PIN, GPIO.LOW)
            if GPIO.input(PIR_PIN) == GPIO.HIGH:
                GPIO.output(LED_PIN, GPIO.HIGH)
                publish_motion()
            time.sleep(3)
    except KeyboardInterrupt:
        print("Exit requested by user.")
    finally:
        cleanup_and_exit()

if __name__ == "__main__":
    main()
