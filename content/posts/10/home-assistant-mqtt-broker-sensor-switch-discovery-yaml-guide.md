---
title: "Home Assistant MQTT Integration: Broker Connection, Discovery, Birth and Last Will, Sensor and Switch YAML"
date: "2026-12-18"
lane: "10"
slug: "home-assistant-mqtt-broker-sensor-switch-discovery-yaml-guide"
author: "AllieCat Productions"
description: "Connect Home Assistant to an MQTT broker, use discovery topics, birth and last-will messages, and configure MQTT sensors and switches with YAML."
tags: ["home-assistant", "mqtt", "mqtt-sensor", "mqtt-switch", "mqtt-discovery", "smart-home"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant MQTT Integration: Broker Connection, Discovery, Birth and Last Will, Sensor and Switch YAML

The Home Assistant MQTT integration connects a broker to Home Assistant and
covers everything from the first broker connection to per-item YAML for sensors
and switches. This guide pulls together the three official pages: the MQTT
integration, the MQTT sensor, and the MQTT switch, so you can wire up a broker,
turn on discovery, and define entities without guessing at the configuration
keys. All configuration details reflect the official Home Assistant
documentation as of 2026-12-18.

## Broker Connection and TLS

Home Assistant connects to the broker through the MQTT integration, configured
from Settings > Devices & Services. The documentation walks through setting up
a broker, including a standalone Mosquitto broker, and the broker configuration
settings themselves.

For encrypted connections, the docs show generating a certificate authority and
client certificates with OpenSSL:

```bash
openssl req -x509 -newkey rsa:4096 -sha256 -days 3650 -nodes \
  -keyout mqtt_ca.key -out mqtt_ca.crt -subj "/CN=MQTT CA"
```

Then the server and client certificates are issued against that CA:

```bash
openssl req -newkey rsa:2048 -nodes -keyout mqtt_server.key \
  -out mqtt_server.csr -subj "/CN=core-mosquitto"
openssl x509 -req -in mqtt_server.csr -CA mqtt_ca.crt -CAkey mqtt_ca.key \
  -CAcreateserial -sha256 -days 365 -extfile mqtt_server.ext \
  -out mqtt_server.crt
```

On the Home Assistant side the broker is the official Mosquitto Broker app
(formerly known as the Mosquitto Broker add-on). Its certificate and
enforcement options are set in the app's Configuration tab -- not in Home
Assistant's configuration.yaml:

```yaml
certfile: mqtt_server.crt
keyfile: mqtt_server.key
cafile: mqtt_ca.crt
require_certificate: true
```

With `require_certificate` turned on, clients that connect on the encrypted
ports (8883 by default, and 8884 for WebSockets) must present a client
certificate signed by your CA, and must also log in with a username and
password. Unencrypted connections on ports 1883 and 1884 are not affected.

On a standalone Mosquitto broker you run yourself, the same setup becomes a
TLS listener in your Mosquitto configuration:

```text
listener 8883
cafile /etc/mosquitto/certs/mqtt_ca.crt
certfile /etc/mosquitto/certs/mqtt_server.crt
keyfile /etc/mosquitto/certs/mqtt_server.key
require_certificate true
use_identity_as_username true
```

With `use_identity_as_username`, Mosquitto uses the common name (CN) of the
client certificate as the username, and no password is needed -- so the
username/password login above applies to the add-on setup, while the
standalone listener derives the username from the certificate instead.

## MQTT Discovery Topics

MQTT discovery is enabled by default, and can be turned off. The prefix for
the discovery topic defaults to `homeassistant`, and can be changed from the
MQTT integration's Configure MQTT Options page under Settings > Devices &
Services.

Discovery topics follow a specific format:

```text
<discovery_prefix>/<component>/[<node_id>/]<object_id>/config
```

- `discovery_prefix` defaults to `homeassistant` and can be changed.
- `component` is one of the supported MQTT integrations, for example
  `binary_sensor`, or `device` in the case of device discovery.
- `node_id` is optional: the ID of the node providing the topic. It is not
  used by Home Assistant but can carry information about the origin of a
  discovery message.

To remove the components of a device, publish an empty (retained) string
payload to the discovery topic. This removes all components of the device,
including disabled entities, and clears the published discovery payload.

## Birth and Last Will Messages

The MQTT integration supports Birth and Last Will and Testament (LWT)
messages. The birth message is used to send a message after the service has
started, and the last will message is used to notify other clients about a
disconnected client.

Note that the LWT message will be sent both in case of a clean disconnect (for
example, Home Assistant shutting down) and in case of an unclean disconnect
(for example, Home Assistant crashing or losing its network connection).

## Availability Topics

External devices publish availability updates so Home Assistant knows when an
MQTT entity is online or offline:

- `availability_topic`: the MQTT topic subscribed to receive availability
  (online/offline) updates. It must not be used together with `availability`.
- `availability_mode`: controls how availability is interpreted, with a
  default of `latest`; the valid entries are `all`, `any`, and `latest`.
- `payload_available`: the payload that represents the available state,
  defaulting to `online`.
- `payload_not_available`: the payload that represents the unavailable state,
  defaulting to `offline`.

A typical test is to publish the availability payload straight from the
command line:

```bash
mosquitto_pub -h 127.0.0.1 -t home/bedroom/switch1/available -m "online"
```

## QoS and Retain Behavior

Per-item options control message delivery:

- `qos`: the maximum QoS level used when receiving and publishing messages,
  with a default of 0.
- `retain`: whether the published message should have the retain flag,
  defaulting to false.
- `message_expiry_interval`: controls how long queued or retained messages
  sent from Home Assistant persist at the broker for offline subscribers,
  which prevents the broker from retaining stale messages. The expected value
  is a JSON mapping, for example `{"days": 1, "hours": 2, "minutes": 20,
  "seconds": 30}`.

## MQTT Sensor YAML

An MQTT sensor reads its values from a topic. The core configuration keys:

- `state_topic` (required): the MQTT topic subscribed to receive sensor values.
- `value_template`: a template that extracts the value from the message.
- `unit_of_measurement`: the units of measurement of the sensor, if any.
- `device_class`: the type/class of the sensor, used for the icon in the
  frontend.
- `state_class`: the state class of the sensor.
- `json_attributes_topic`: the topic subscribed to receive a JSON dictionary
  payload that is then set as sensor attributes.

The simplest documented example:

```yaml
# Example configuration.yaml entry
mqtt:
  sensor:
    - name: "Bedroom Temperature"
      state_topic: "home/bedroom/temperature"
```

A sensor can also be tied to a device registry entry, which only works when
`unique_id` is set:

```yaml
# Example configuration.yaml entry
mqtt:
  sensor:
    - name: "turned on"
      state_topic: "pump/timestamp_on"
      device_class: "timestamp"
      value_template: "{{ as_datetime(value) }}"
      unique_id: "hp_1231232_ts_on"
      device:
        name: "Heat pump"
        identifiers:
          - "hp_1231232"
```

The same configuration sent as a discovery payload is a JSON mapping:

```json
{
  "name": "turned on",
  "state_topic": "pump/timestamp_on",
  "device_class": "timestamp",
  "value_template": "{{ as_datetime(value) }}",
  "unique_id": "hp_1231232_ts_on",
  "device": {
    "name": "Heat pump",
    "identifiers": ["hp_1231232"]
  }
}
```

## MQTT Switch YAML

An MQTT switch publishes commands to change its state. The core keys:

- `command_topic` (required): the MQTT topic to publish commands to.
- `state_topic`: the topic subscribed to receive state updates. A "None"
  payload resets the switch to an unknown state; an empty payload is ignored.
- `payload_on` / `payload_off`: the payloads representing on and off state,
  defaulting to `ON` and `OFF`. They are used both for comparing the value in
  `state_topic` and for sending commands to `command_topic`.
- `state_on` / `state_off`: used when the value representing on/off state in
  `state_topic` differs from the value sent to `command_topic`.
- `optimistic`: defines whether the switch works in optimistic mode. It
  defaults to true if no `state_topic` is defined, else false.

A full documented example:

```yaml
# Example configuration.yaml entry
mqtt:
  - switch:
      unique_id: bedroom_switch
      name: "Bedroom Switch"
      state_topic: "home/bedroom/switch1"
      command_topic: "home/bedroom/switch1/set"
      availability:
        - topic: "home/bedroom/switch1/available"
      payload_on: "ON"
      payload_off: "OFF"
      state_on: "ON"
      state_off: "OFF"
      optimistic: false
      qos: 0
      retain: true
```

All YAML examples above are doc-grounded and parse-checked, but not tested in
a running Home Assistant instance.

## Sources

- [MQTT integration - Home Assistant](https://www.home-assistant.io/integrations/mqtt/) (accessed 2026-12-18)
- [MQTT sensor - Home Assistant](https://www.home-assistant.io/integrations/sensor.mqtt/) (accessed 2026-12-18)
- [MQTT switch - Home Assistant](https://www.home-assistant.io/integrations/switch.mqtt/) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
