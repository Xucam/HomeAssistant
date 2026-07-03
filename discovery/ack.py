#!/usr/bin/env python3

import json
import os
import time
import yaml
import paho.mqtt.client as mqtt

CONFIG_FILE = "/app/config.yaml"

with open(CONFIG_FILE, "r") as f:
    config = yaml.safe_load(f)

mqtt_cfg = config["mqtt"]

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

# From the environment
client.username_pw_set(
    os.environ["MQTT_USER"],
    os.environ["MQTT_PASSWORD"],
)

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker")
        client.subscribe("qingping/+/up")
    else:
        print(f"MQTT connection failed ({reason_code})")


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
    except json.JSONDecodeError:
        return

    msg_type = str(payload.get("type"))

    if msg_type not in ("17", "40"):
        return

    if payload.get("need_ack") not in (1, "1"):
        return

    msg_id = payload.get("id")
    if msg_id is None:
        return

    ack = {
        "type":"18",
        "timestamp": payload.get("timestamp", int(time.time())),
        "ack_id": msg_id, 
        "code": 0,
    }

    topic = msg.topic.replace("/up", "/down")

    result = client.publish(
        topic,
        json.dumps(ack, separators=(",", ":"))
    )

    if result.rc != 0:
        print(f"Failed to publish ACK id={payload['id']} rc={result.rc}")
    

client.on_connect = on_connect
client.on_message = on_message

client.connect(
    mqtt_cfg["host"],
    mqtt_cfg["port"],
    60,
)

client.loop_forever()
