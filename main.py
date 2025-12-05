# main.py - Greenhouse Monitoring System
import os
import json
import datetime
from dotenv import load_dotenv
import google.generativeai as genai
from mqtt_handler import MQTTHandler
from email_handler import get_email_summary
from sensor_analyzer import analyze_greenhouse_conditions, get_greenhouse_score

# Load environment variables
load_dotenv()

# CONFIGURE GEMINI HERE
try:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
except Exception as e:
    print(f"FATAL: Could not configure Gemini API. Check GEMINI_API_KEY in .env. Error: {e}")

MQTT_BROKER = os.getenv("MQTT_BROKER", "broker.hivemq.com")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_TOPIC_SENSOR = os.getenv("MQTT_TOPIC_SENSOR", "greenhouse/sensor")
MQTT_TOPIC_BACKEND = os.getenv("MQTT_TOPIC_BACKEND", "greenhouse/backend")

def summarize_emails():
    """Get email summary from email_handler"""
    try:
        return get_email_summary()
    except Exception as e:
        print(f"⚠️ Email summary error: {e}")
        return "No alerts"

def determine_greenhouse_urgency(email_summary, severity, health_score, motion):
    """Determine urgency level based on greenhouse conditions"""
    urgency = "low"
    
    # Critical greenhouse conditions
    if severity == "critical":
        urgency = "critical"
    elif severity == "warning" and motion:
        urgency = "high"  # Farmer present during warning
    elif "urgent" in email_summary.lower() or "alert" in email_summary.lower():
        urgency = "high"
    elif health_score < 50:
        urgency = "high"  # Poor plant health
    elif severity == "warning":
        urgency = "medium"
    elif severity == "attention":
        urgency = "medium"
    
    return urgency

def on_message(client, userdata, msg):
    """Handle incoming MQTT sensor data from ESP32"""
    data = msg.payload.decode()
    print(f"\n{'='*70}")
    print(f"🌱 Received from Greenhouse ESP32: {data}")
    print(f"{'='*70}")

    try:
        # Parse sensor data (JSON format from ESP32)
        if data.startswith('{'):
            doc = json.loads(data)
            temp = float(doc.get("temperature", 0))
            humidity = float(doc.get("humidity", 0))
            co2 = int(doc.get("co2", 400))
            light = int(doc.get("light", 50))
            motion = doc.get("motion", False)
            device_id = doc.get("device_id", "Unknown")
        else:
            # Fallback legacy CSV format
            values = [x.strip() for x in data.split(",")]
            temp = float(values[0])
            humidity = float(values[1])
            co2 = int(float(values[2])) if len(values) > 2 else 400
            light = int(float(values[3])) if len(values) > 3 else 50
            motion = bool(int(values[4])) if len(values) > 4 else False
            device_id = "GH001"

        print(f"🌿 Greenhouse Sensor Data (Device {device_id}):")
        print(f"   🌡️  Temperature: {temp}°C {'✅' if 18<=temp<=27 else '⚠️'}")
        print(f"   💧 Humidity: {humidity}% {'✅' if 50<=humidity<=70 else '⚠️'}")
        print(f"   🌬️  CO₂: {co2}ppm {'✅' if 400<=co2<=1500 else '⚠️'}")
        print(f"   ☀️  Light: {light}% {'✅' if light>=25 else '⚠️'}")
        print(f"   🚶 Activity: {'Farmer Present' if motion else 'Automated Mode'}")

        # Log greenhouse data
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open("greenhouse_log.txt", "a") as f:
            f.write(f"{timestamp} - T:{temp}°C, H:{humidity}%, CO2:{co2}ppm, L:{light}%, Activity:{'YES' if motion else 'NO'}\n")

        # ========== ANALYZE GREENHOUSE CONDITIONS (GEMINI AI) ==========
        ai_structured_output, severity = analyze_greenhouse_conditions(temp, humidity, co2, light, motion)
        health_score = get_greenhouse_score(temp, humidity, co2, light, motion)
        
        # --- PARSE AI STRUCTURED OUTPUT ---
        # Format: [LED=ACTION, SPEAKER=ACTION, TONE=PATTERN] | QUOTE 1: text | QUOTE 2: text
        parts = ai_structured_output.split(' | ')
        
        # Parse Action Codes
        action_codes_raw = parts[0].strip('[]')
        action_parts = action_codes_raw.split(', ')
        
        led_action = "GREEN_STEADY"
        speaker_action = "NONE"
        tone_pattern = "NONE"
        
        for part in action_parts:
            if '=' in part:
                key, value = part.split('=', 1)
                if key.strip() == "LED":
                    led_action = value.strip()
                elif key.strip() == "SPEAKER":
                    speaker_action = value.strip()
                elif key.strip() == "TONE":
                    tone_pattern = value.strip()

        # Combine the two AI quotes
        if len(parts) >= 3:
            quote_1 = parts[1].split(': ', 1)[-1].strip()
            quote_2 = parts[2].split(': ', 1)[-1].strip()
            greenhouse_advice = f"Climate: {quote_1} *** Growth: {quote_2}"
        else:
            greenhouse_advice = "AI analysis in progress. Please wait..."

        print(f"\n🤖 Greenhouse AI Analysis:")
        print(f"   💡 LED Pattern: {led_action}")
        print(f"   🔊 Speaker Action: {speaker_action}")
        print(f"   🎵 Tone Pattern: {tone_pattern}")
        print(f"   📊 Severity: {severity.upper()}")
        print(f"   🌱 Plant Health Score: {health_score}/100")
        print(f"   📝 Advice: {greenhouse_advice[:80]}...")

        # ========== GET EMAIL/ALERTS SUMMARY ==========
        email_summary = summarize_emails()
        print(f"\n📧 System Alerts: {email_summary}")

        # ========== DETERMINE URGENCY ==========
        urgency = determine_greenhouse_urgency(email_summary, severity, health_score, motion)
        print(f"⚡ Priority Level: {urgency.upper()}")

        # ========== BUILD MQTT MESSAGE FOR ESP32 ==========
        message = {
            "temperature": temp,
            "humidity": humidity,
            "co2": co2,
            "light": light,
            "motion": motion,
            "quote": greenhouse_advice, 
            "email_summary": email_summary, 
            "urgency": urgency, 
            "health_score": health_score, 
            "severity": severity,
            "timestamp": timestamp,
            "device_id": device_id,
            "led_action": led_action,
            "speaker_action": speaker_action,
            "tone_pattern": tone_pattern
        }

        # ========== PUBLISH BACK TO ESP32 ==========
        mqtt_handler.publish(message)
        print(f"\n✅ Published to {MQTT_TOPIC_BACKEND}")
        print(f"   🌿 Greenhouse Status: {severity.upper()}")
        print(f"   🎯 Action: {led_action} | {tone_pattern}")
        print(f"{'='*70}\n")

    except ValueError as e:
        print(f"❌ Data parsing error: {e}")
        print(f"   Raw data: {data}")
    except json.JSONDecodeError as e:
        print(f"❌ JSON decode error: {e}")
        print(f"   Raw data: {data}")
    except Exception as e:
        print(f"❌ Processing error: {e}")
        import traceback
        traceback.print_exc()

# Initialize MQTT handler
mqtt_handler = MQTTHandler(
    broker=MQTT_BROKER,
    port=MQTT_PORT,
    topic_sensor=MQTT_TOPIC_SENSOR,
    topic_backend=MQTT_TOPIC_BACKEND,
    on_message_callback=on_message,
)

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🌱 GREENHOUSE MONITORING SYSTEM Starting...")
    print("="*70)
    print(f"📡 MQTT Broker: {MQTT_BROKER}:{MQTT_PORT}")
    print(f"📥 Listening on: {MQTT_TOPIC_SENSOR}")
    print(f"📤 Publishing to: {MQTT_TOPIC_BACKEND}")
    print(f"🤖 AI Engine: Gemini API (Greenhouse Optimized)")
    print(f"📊 Monitoring: Temperature, Humidity, CO₂, Light, Activity")
    print(f"🎯 Optimal Ranges:")
    print(f"   🌡️  Temp: 18-27°C | 💧 Humidity: 50-70%")
    print(f"   🌬️  CO₂: 400-1500ppm | ☀️ Light: 25-75%")
    print("="*70 + "\n")
    
    mqtt_handler.connect()
    print("✅ Greenhouse system active... Press Ctrl+C to stop\n")
    
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down greenhouse system...")
        mqtt_handler.disconnect()
        print("✅ System stopped cleanly")