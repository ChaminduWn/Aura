import os
import google.generativeai as genai

# NOTE: genai.configure() must be called in main.py before this file's functions are used.

# --- GREENHOUSE QUALITATIVE CLASSIFICATION ---
def classify_greenhouse_data(temp, humid, gas, light):
    """Translates raw sensor data into greenhouse-specific qualitative states."""
    
    # Temperature (Greenhouse optimal: 18-27°C)
    if temp >= 32: temp_state = "CRITICAL HIGH (Plant Stress)"
    elif temp >= 28: temp_state = "HIGH (Reduce Heat)"
    elif temp >= 18: temp_state = "OPTIMAL (Ideal Growth)"
    elif temp >= 12: temp_state = "LOW (Increase Heat)"
    else: temp_state = "CRITICAL LOW (Frost Risk)"
        
    # Humidity (Greenhouse optimal: 50-70%)
    if humid >= 85: humid_state = "CRITICAL HIGH (Fungal Risk)"
    elif humid >= 75: humid_state = "HIGH (Increase Ventilation)"
    elif humid >= 50: humid_state = "OPTIMAL (Perfect Range)"
    elif humid >= 30: humid_state = "LOW (Increase Misting)"
    else: humid_state = "CRITICAL LOW (Severe Dryness)"
        
    # Gas/CO2 (Greenhouse: 400-1200 ppm ideal, >2000 needs ventilation)
    if gas >= 3000: gas_state = "CRITICAL HIGH (Toxic Level)"
    elif gas >= 2000: gas_state = "HIGH (Open Vents)"
    elif gas >= 800: gas_state = "OPTIMAL (Good for Photosynthesis)"
    elif gas >= 400: gas_state = "MODERATE (Adequate)"
    else: gas_state = "LOW (Add CO2 if possible)"
        
    # Light (LDR - critical for photosynthesis)
    if light >= 75: light_state = "HIGH (Possible Scorching)"
    elif light >= 50: light_state = "OPTIMAL (Full Photosynthesis)"
    elif light >= 25: light_state = "MODERATE (Adequate Growth)"
    else: light_state = "LOW (Supplement Needed)"
        
    return temp_state, humid_state, gas_state, light_state

# --- GREENHOUSE HEALTH SCORE ---
def get_greenhouse_score(temp, humid, gas, light, motion):
    """Calculates a greenhouse health score out of 100 based on plant growing conditions."""
    score = 100
    
    # Temperature penalties (optimal: 18-27°C)
    if temp > 32 or temp < 12: score -= 30  # Critical
    elif temp > 28 or temp < 15: score -= 15  # Warning
    elif temp < 18 or temp > 27: score -= 5   # Slight deviation
        
    # Humidity penalties (optimal: 50-70%)
    if humid > 85 or humid < 30: score -= 25  # Critical
    elif humid > 75 or humid < 40: score -= 12  # Warning
    elif humid < 50 or humid > 70: score -= 5   # Slight deviation
        
    # Gas/CO2 penalties
    if gas >= 3000: score -= 35  # Toxic
    elif gas >= 2000: score -= 15  # High
    elif gas < 400: score -= 5  # Too low
    
    # Light penalties (critical for growth)
    if light < 15: score -= 20  # Too dark
    elif light < 25: score -= 10  # Low
    elif light > 80: score -= 15  # Too bright (scorching)
    
    # Motion bonus (indicates active monitoring/maintenance)
    if motion and score < 80: score += 5
    
    return max(0, min(100, score))

# --- GREENHOUSE AI ANALYZER ---
def analyze_greenhouse_conditions(temp, humid, gas, light, motion):
    """
    Generates greenhouse-specific AI advice with two quotes and action codes.
    Returns: (structured_output_string, severity_level)
    """
    try:
        # 1. Classify the raw data
        temp_s, humid_s, gas_s, light_s = classify_greenhouse_data(temp, humid, gas, light)
        
        # 2. Determine Severity and Action Codes for Greenhouse
        if gas_s.startswith("CRITICAL") or temp_s.startswith("CRITICAL") or humid_s.startswith("CRITICAL"):
            severity = "critical"
            led_action = "RED_BLINK"
            speaker_action = "ALERT_CRITICAL"
            tone_pattern = "GREENHOUSE_EMERGENCY"
        elif gas_s.startswith("HIGH") or temp_s.startswith("HIGH") or humid_s.startswith("HIGH"):
            severity = "warning"
            led_action = "ORANGE_PULSE"
            speaker_action = "ALERT_WARNING"
            tone_pattern = "GREENHOUSE_WARNING"
        elif temp_s.startswith("LOW") or humid_s.startswith("LOW") or light_s.startswith("LOW"):
            severity = "attention"
            led_action = "YELLOW_SLOW"
            speaker_action = "ALERT_ATTENTION"
            tone_pattern = "GREENHOUSE_ATTENTION"
        else:
            severity = "optimal"
            led_action = "GREEN_STEADY"
            speaker_action = "NONE"
            tone_pattern = "NONE"

        # 3. Generate Greenhouse-Specific AI Prompt
        prompt = f"""You are an expert greenhouse automation system AI. The greenhouse environment is:
Temperature: {temp_s}, Humidity: {humid_s}, CO2/Gas: {gas_s}, Light: {light_s}.
Motion Activity: {'Farmer present' if motion else 'No activity'}.

Generate output in this exact format:
[LED={led_action}, SPEAKER={speaker_action}, TONE={tone_pattern}] | QUOTE 1: [text] | QUOTE 2: [text]

Instructions for greenhouse quotes:
1. QUOTE 1 (Climate Control): Focus on temperature ({temp_s}) and humidity ({humid_s}). Give ONE specific action: 
   - If too hot: "Open vents" or "Turn on fans" or "Activate shade cloth"
   - If too cold: "Close vents" or "Turn on heaters" or "Seal greenhouse"
   - If too humid: "Increase ventilation" or "Run dehumidifier"
   - If too dry: "Activate misting system" or "Water plants"

2. QUOTE 2 (Growth Optimization): Focus on CO2/gas ({gas_s}) and light ({light_s}). Give ONE specific action:
   - If CO2 high: "Open exhaust fans immediately"
   - If CO2 optimal: "CO2 levels support strong photosynthesis"
   - If light low: "Supplement with grow lights"
   - If light high: "Deploy shade to prevent leaf burn"

3. Keep each quote under 25 words, action-oriented, and use greenhouse terminology.
4. Be direct and urgent for critical conditions."""

        # Call Gemini API
        model = genai.GenerativeModel("gemini-2.0-flash-exp")
        response = model.generate_content(prompt)
        
        return response.text.strip(), severity
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        # Fallback greenhouse message
        fallback = f"[LED={led_action}, SPEAKER={speaker_action}, TONE={tone_pattern}] | QUOTE 1: System error - climate data unavailable. Check sensors. | QUOTE 2: Manual greenhouse inspection required."
        return fallback, severity