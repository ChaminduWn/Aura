# 🌱 Aura - Greenhouse AI Monitoring System

<center> <img width="1024" height="918" alt="Aura" src="https://github.com/user-attachments/assets/a48bd31c-cd58-4040-a4cd-ad3f14f74ea8" /> </center>

An intelligent IoT-based greenhouse monitoring system that collects real-time environmental data from sensors, analyzes it using Google Gemini AI, provides actionable advice, summarizes email alerts, and displays information on a TFT screen with visual and audible indicators. The system helps optimize greenhouse conditions for plant growth, detects issues early, and notifies users via integrated alerts.  
The system runs on an ESP32 microcontroller for sensor data collection and display, with a Python backend for AI analysis and MQTT communication. It's designed for hobbyists, farmers, or researchers interested in automated greenhouse management.


# Project Video 
https://github.com/user-attachments/assets/defeaebc-5ada-42b2-90b7-9f9d09963046

## ✨ Features
- 📊 Real-time monitoring: Temp, humidity, CO2, light, motion.
- 🤖 AI analysis: Advice, health score (0-100), severity.
- 📧 Email summaries: AI-condensed unread alerts.
- 🖥️ TFT display: Rotates sensors, advice, alerts.
- 🚨 LED/Buzzer: Patterns for severity.
- 📡 MQTT: ESP32 ↔ Python backend.
- 📝 Logging: Sensor data to file.

## 🔍 Overview
- ESP32 reads sensors.
- Publishes to MQTT.
- Backend analyzes with AI, summarizes emails, determines urgency.
- Publishes back processed data.
- ESP32 updates display, LED, buzzer.

## 🧰 Inputs
- **Sensors:**
  - DHT22: Temperature and Humidity. 🌡️💧
  - PIR (Motion Sensor): Detects farmer presence/activity. 🚶
  - LDR (Light Dependent Resistor): Measures light intensity (0-100%). ☀️
  - Gas Sensor (e.g., MQ-135): Measures CO2/gas levels (analog reading). 🌬️
- Email: Unread emails from Gmail inbox. 📬
- AI Inputs: Sensor values fed to Gemini for analysis. 🧠

## 🧰 Outputs
- TFT Display: Sensor readings, AI advice, email summaries, health score, severity. 📺
- RGB LED: Color patterns (green steady=optimal, red blink=critical). 💡
- Buzzer: Tone patterns for alerts, connections, motion. 🔊
- Logs: Sensor data saved to `greenhouse_log.txt`. 📄
- Console: Debug prints for monitoring. 🖥️

## 🛠️ Hardware
- ESP32 board.
- 🌡️ DHT22, 🚶 PIR, ☀️ LDR, 🌬️ Gas sensor.
- 🖼️ TFT (320x240).
- 🌈 RGB LED, 🔊 Buzzer.
- ⚡ Wires, breadboard, 5V power.

**Pins:**  
DHT -> 27  
PIR -> 26  
LDR -> 35  
Gas -> 34  
Buzzer -> 25  
RGB LED -> 33, 32, 14

## 💻 Software
- Arduino IDE (ESP32)
- Python 3.8+
- Python libs: `paho-mqtt`, `google-generativeai`, `dotenv`, `imaplib`, `email`.
- Arduino libs: `TFT_eSPI`, `PubSubClient`, `ArduinoJson`, `DHT`.

## 📥 Installation
- Arduino
  - Install IDE, ESP32 support.
  - Install required libraries: TFT_eSPI, PubSubClient, ArduinoJson, DHT.
  - Open .ino file, update WiFi.
  - Upload to ESP32.

## ⚙️ Configuration

Create `.env` from `.env.example`:

GEMINI_API_KEY=your_gemini_api_key_here
EMAIL_USER=your_email@gmail.com

EMAIL_PASS=your_app_password
MQTT_BROKER=broker.hivemq.com
MQTT_PORT=1883
MQTT_TOPIC_SENSOR=greenhouse/sensor
MQTT_TOPIC_BACKEND=greenhouse/backend


## 🚀 Usage

- Run Python backend: `python main.py`
- Power ESP32
- Monitor TFT display; test emails
- Stop: `Ctrl+C`; reset ESP32

## 🔧 How It Works

- Flow: Sensors → MQTT → AI → MQTT → Display/Alerts

**Normal Ranges:**

- Temp: 18-27°C
- Humidity: 50-70%
- CO2: 400-1500ppm
- Light: >=25%

**Severity:** Critical / Warning / Attention / Optimal

## 🐛 Troubleshooting

- MQTT: Check broker/WiFi
- AI: Verify key/quota
- Email: IMAP/password
- Display: Pins/library
- Sensors: Wiring/calibration
- Debug: Serial monitor, Python console

## 🤝 Contributing

Fork, branch, PR. Use Issues for bugs.

## 🧰 Tech Stack

- Hardware: ESP32, sensors, display, LED, buzzer
- Firmware: Arduino/C++ (WiFi, MQTT, JSON)
- Backend: Python (MQTT, Gemini, IMAP)
- Communication: MQTT (HiveMQ)
- AI: Google Gemini
- Data: JSON, TXT logging


# System Diagram
<img width="1050" height="600" alt="system diagram" src="https://github.com/user-attachments/assets/6ac35fa3-ad0f-4b6f-a838-91ebb69bcf63" />

# VS code output
<img width="936" height="500" alt="Screenshot 2025-12-05 191051" src="https://github.com/user-attachments/assets/54fa793e-64fc-4424-b46d-cee910928174" />
