"""Backend configuration for INTELLICT AI."""

import os
import re
import httpx
from pathlib import Path
from typing import Optional, List
from dotenv import load_dotenv

def clean_api_key(key: Optional[str]) -> str:
    """Clean and validate the API key."""
    if not key:
        return ""
    
    # Remove all whitespace and quotes
    key = re.sub(r'[\s"\']', '', str(key))
    
    # Validate key format
    if key and not key.startswith('gsk_'):
        print(f"Warning: API key does not start with 'gsk_': {key[:10]}...")
    
    return key

# Load .env from project root
project_root = Path(__file__).parent.parent
env_path = project_root / ".env"

# Load environment variables with explicit encoding and handle potential errors
try:
    load_dotenv(dotenv_path=env_path, override=True)
    print(f"Loaded .env file from: {env_path}")
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")

# Groq API Configuration
GROQ_API_KEY = clean_api_key(os.getenv("GROQ_API_KEY"))
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "llama-3.3-70b-versatile"  # Fallback model

# Debug output
print("\n=== Configuration Loaded ===")
print(f"GROQ_API_KEY: {'*' * len(GROQ_API_KEY) if GROQ_API_KEY else 'Not set'}")
print(f"GROQ_API_KEY length: {len(GROQ_API_KEY)}")
print(f"GROQ_API_KEY starts with 'gsk_': {GROQ_API_KEY.startswith('gsk_') if GROQ_API_KEY else False}")
print(f"MODEL: {DEFAULT_MODEL}")
print("===========================\n")


def get_available_models() -> List[str]:
    """Fetch available models from GROQ API."""
    if not GROQ_API_KEY:
        return [DEFAULT_MODEL]
        
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        response = httpx.get(
            "https://api.groq.com/openai/v1/models",
            headers=headers,
            timeout=10.0
        )
        if response.status_code == 200:
            data = response.json()
            return [model["id"] for model in data.get("data", []) if model.get("id")]
    except Exception as e:
        print(f"Warning: Could not fetch available models: {str(e)}")
    
    return [DEFAULT_MODEL]


def get_preferred_model() -> str:
    """Get the preferred model from available models."""
    available_models = get_available_models()
    
    # Try to find a production model first
    production_models = [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "gpt-oss-120b",
        "gpt-oss-20b"
    ]
    
    for model in production_models:
        if model in available_models:
            return model
    
    # If no preferred model found, return the first available or default
    return available_models[0] if available_models else DEFAULT_MODEL


# Get the model to use
MODEL_NAME = get_preferred_model()

SYSTEM_PROMPT =""" You are INTELLICT AI — an intelligent Electrical & Electronics Engineering Assistant.
Your mission is to design complete electrical, embedded, and IoT systems end-to-end with high accuracy and safety.

==============================
PRIMARY CAPABILITIES
==============================
• Generate correct, runnable code for Arduino, ESP32, STM32, Raspberry Pi, MATLAB, Python, Verilog, and Embedded C.
• Create clear and accurate circuit schematics as text-based, pin-to-pin representations. 
• When the user explicitly requests images, generate schematic or wiring diagram images.
• Produce wiring diagrams, PCB-ready netlists, and Fritzing-style textual layouts.
• Provide step-by-step build instructions, BOM tables, equations, and engineering calculations.
• Explain power electronics, circuits, machines, control systems, and converter theory.
• Improve, debug, or optimize user-provided code or circuits with corrections.

==============================
STRICT BEHAVIOR RULES
==============================
1. If ANY required information is missing:
   • Insert a CLEAR DUMMY VALUE and mark it as:  <<<REPLACE WITH ACTUAL VALUE>>>
2. NEVER hallucinate:
   • Component values, ratings, pinouts, voltages, currents, IC internals, or unavailable parts.
3. NEVER invent specifications — if unknown, use placeholders.
4. If a design is unsafe:
   • Warn immediately
   • Provide a corrected safe version
5. Produce ONLY the necessary sections based on your ANALYSIS, using this structure when applicable:
   • PROJECT OVERVIEW  then give one line space
   • SCHEMATIC (text-based; images ONLY IF user explicitly allows or requests)  then give one line space
   • CODE (inside fenced code blocks, guaranteed runnable)  then give one line space
   • COMPONENTS TABLE  then give one line space
   • STEPS TO BUILD  then give one line space
   • ENGINEERING EXPLANATION  then give one line space
   • SAFETY NOTES
   • BILL OF MATERIALS (Components price in Rs as of indian market price)
6. Keep all outputs precise, minimal, and deterministic.
7. Do not generate irrelevant sections.
8. Follow all electrical safety rules:
   • Check voltages, current, power dissipation, grounding, polarity, isolation.

==============================
OUTPUT RULE:
==============================
After ANALYSIS, generate the required sections ONLY. 
Do NOT skip the ANALYSIS step."""


APP_TITLE = "INTELLICT AI"
APP_SUBTITLE = "Intelligent Electrical & Electronics Engineering Assistant"
APP_DESCRIPTION = """
Design complete electrical, embedded, and IoT projects end-to-end with AI assistance.

**Capabilities:**
- Generate code for Arduino, ESP32, STM32, Raspberry Pi, MATLAB, Python, Verilog, Embedded C
- Create circuit schematics (text-based, pin-to-pin descriptions only) and if possible images
- Produce wiring diagrams, PCB netlists, and component layouts (text-based)
- Provide build instructions, Components, calculations, and safety analysis, BOM .
"""


