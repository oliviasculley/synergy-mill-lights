# Synergy door

ESP8266 (Wemos D1 mini) door sensor. The limit switch reports the tongue, and the relay follows it. Slack still gets a message when the door locks or unlocks.

## Hardware

- Board in the Arduino IDE: LOLIN(WEMOS) D1 R2 & mini
- Limit switch on D1 (GPIO5), other side to ground. The pin uses the internal pull-up. Closed means the tongue is up.
- Relay signal on D2 (GPIO4). Module jumper on H. DC+ from the D1 mini 5V pin, DC− to GND. D2 high (3.3 V) turns the coil on. D2 low turns it off.
- Relay turns on when the switch is closed, and off when it is released.

## Features

- Sends Slack webhook messages on door state changes
- Debounced switch input (0.5 s) to prevent duplicate notifications
- Automatic WiFi reconnection
- OTA firmware updates via web interface with server-side authentication
- mDNS for easy network discovery

## Configuration

Edit the following constants in `door-code.ino` before flashing:

| Constant | Description |
|----------|-------------|
| `host` | mDNS hostname |
| `ssid` | WiFi network name |
| `password` | WiFi password |
| `slackWebhook` | Slack incoming webhook URL |
| `otaUser` | OTA update login username |
| `otaPassword` | OTA update login password |

## OTA Updates

1. Navigate to `http://<host>.local/` in a browser
2. Log in with OTA credentials
3. Upload a compiled `.bin` firmware file

## Dependencies

- [ArduinoJson](https://github.com/bblanchon/ArduinoJson) version 7
- ESP8266 Arduino core (ESP8266WiFi, ESP8266WebServer, ESP8266mDNS, Updater)
