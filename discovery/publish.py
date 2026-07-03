#!/usr/bin/env python3

import json
import os
import yaml
import paho.mqtt.client as mqtt


def publish_qingping(client, device):
    mac = device["mac"].upper()
    name = device["name"]

    # MQTT topic the Qingping publishes to
    state_topic = (
        f"qingping/{{{mac[0:2]}-{mac[2:4]}-{mac[4:6]}-"
        f"{mac[6:8]}-{mac[8:10]}-{mac[10:12]}}}/up"
    )

    device_id = f"qingping_{mac}"

    device_info = {
        "identifiers": [device_id],
        "manufacturer": "Qingping",
        "model": "Air Monitor 2",
        "name": name,
    }

    sensors = [
        {
            "key": "temperature",
            "name": "Temperature",
            "path": "sensorData[0].temperature.value",
            "device_class": "temperature",
            "unit": "°C",
        },
        {
            "key": "humidity",
            "name": "Humidity",
            "path": "sensorData[0].humidity.value",
            "device_class": "humidity",
            "unit": "%",
        },
        {
            "key": "co2",
            "name": "CO₂",
            "path": "sensorData[0].co2.value",
            "device_class": "carbon_dioxide",
            "unit": "ppm",
        },
        {
            "key": "pm25",
            "name": "PM2.5",
            "path": "sensorData[0].pm25.value",
            "device_class": "pm25",
            "unit": "µg/m³",
        },
        {
            "key": "pm10",
            "name": "PM10",
            "path": "sensorData[0].pm10.value",
            "device_class": "pm10",
            "unit": "µg/m³",
        },
        {
            "key": "tvoc",
            "name": "TVOC Index",
            "path": "sensorData[0].tvoc_index.value",
            "unit": "IU",
        },
        {
            "key": "noise",
            "name": "Noise",
            "path": "sensorData[0].noise.value",
            "unit": "dB",
        },
        {
            "key": "battery",
            "name": "Battery",
            "path": "sensorData[0].battery.value",
            "device_class": "battery",
            "unit": "%",
        },
    ]

    for sensor in sensors:

        payload = {
            "name": sensor["name"],
            "unique_id": f"{device_id}_{sensor['key']}",
            "state_topic": state_topic,
            "value_template":
                "{% if value_json.type is defined and value_json.type|string == '17' %}"
                "{{ value_json." + sensor["path"] + " }}"
                "{% endif %}",
            "device": device_info,
        }

        if "device_class" in sensor:
            payload["device_class"] = sensor["device_class"]

#        if "unit" in sensor:
#            payload["unit_of_measurement"] = sensor["unit"]
#            payload["state_class"] = "measurement"

        if "unit" in sensor:
            payload["unit_of_measurement"] = sensor["unit"]

        if "state_class" in sensor:
            payload["state_class"] = sensor["state_class"]
        elif "unit" in sensor:
            payload["state_class"] = "measurement"

        discovery_topic = (
            f"homeassistant/sensor/"
            f"{device_id}/"
            f"{sensor['key']}/config"
        )

        client.publish(
            discovery_topic,
            json.dumps(payload),
            qos=1,
            retain=True,
        )

        print(discovery_topic)


def main():

    with open("config.yaml") as f:
        cfg = yaml.safe_load(f)

    mqtt_cfg = cfg["mqtt"]

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    # From the environment
    client.username_pw_set(
        os.environ["MQTT_USER"],
        os.environ["MQTT_PASSWORD"],
    )

    client.connect(
        mqtt_cfg["host"],
        mqtt_cfg["port"],
        60,
    )

    client.loop_start()

    for device in cfg["devices"]:

        if device["type"] == "qingping_air_monitor_2":
            publish_qingping(client, device)
        else:
            print(f"Unsupported device type: {device['type']}")

    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
