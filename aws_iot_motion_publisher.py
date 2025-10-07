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
PIR_PIN = 11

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

def publish_motion(motion_state):
    payload = {
        "device_id": CLIENT_ID,
        "timestamp": now_iso(),
        "motion_state": motion_state
    }
    mqtt.publish(TOPIC, json.dumps(payload), 0)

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

    last_state = None
    try:
        while True:
            motion_detected = GPIO.input(PIR_PIN) == GPIO.HIGH
            if motion_detected != last_state:
                publish_motion(motion_detected)
                last_state = motion_detected
            time.sleep(1)
    except KeyboardInterrupt:
        print("Exit requested by user.")
    finally:
        cleanup_and_exit()

if __name__ == "__main__":
    main()
