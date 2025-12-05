"""
INTELLICT AI - Streamlit Application
Intelligent Electrical & Electronics Engineering AI Assistant
"""

import streamlit as st
from io import BytesIO
import re
import os

from backend.config import APP_TITLE, APP_SUBTITLE, APP_DESCRIPTION
from backend.groq_client import get_client

try:
    from backend.database import (
        init_database, seed_default_templates,
        create_project, get_projects, get_project, update_project, delete_project,
        create_conversation, get_conversations, get_conversation, update_conversation_title,
        add_message, get_messages,
        get_templates, get_template
    )
    DB_AVAILABLE = True
except Exception as e:
    DB_AVAILABLE = False
    DB_ERROR = str(e)


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    * { color: #ffffff !important; }
    
    body { background-color: #000000 !important; }
    .main-content { background-color: #000000 !important; }
    
    .stApp { background-color: #000000 !important; }
    
    .main-header {
        font-size: 3rem; font-weight: 800; color: #64B5F6 !important;
        margin: 20px 0 10px 0; text-align: center;
    }
    
    .sub-header { font-size: 1.3rem; color: #b0b0b0 !important; text-align: center; margin-bottom: 20px; font-weight: 500; }
    
    .stButton>button { 
        background: linear-gradient(90deg, #1E88E5, #1565C0) !important; color: white !important; 
        font-weight: 600; border-radius: 8px !important; padding: 12px !important; border: none !important;
    }
    
    .stButton>button:hover { 
        background: linear-gradient(90deg, #1565C0, #0D47A1) !important; transform: translateY(-2px); 
        box-shadow: 0 4px 12px rgba(30, 136, 229, 0.4) !important;
    }
    
    .response-box {
        background: #1a1a1a !important; padding: 20px !important; 
        border-radius: 8px; border-left: 5px solid #1E88E5; margin: 15px 0; 
        box-shadow: 0 1px 3px rgba(255,255,255,0.1) !important; line-height: 1.8;
        color: #ffffff !important;
    }
    
    .response-box p { color: #ffffff !important; }
    .response-box li { color: #ffffff !important; }
    .response-box h1, .response-box h2, .response-box h3, .response-box h4 { color: #64B5F6 !important; }
    
    div[data-testid="stChatMessage"] {
        background: #1a1a1a !important; 
        border-radius: 8px !important; padding: 12px !important; margin: 8px 0 !important;
        border-left: 3px solid #1E88E5; color: #ffffff !important;
    }
    
    div[data-testid="stChatMessage"] * { color: #ffffff !important; }
    
    h1 { color: #64B5F6 !important; font-size: 2.2rem !important; margin-top: 20px !important; font-weight: 700 !important; }
    h2 { color: #90CAF9 !important; font-size: 1.8rem !important; margin-top: 18px !important; font-weight: 700 !important; }
    h3 { color: #90CAF9 !important; font-size: 1.4rem !important; margin-top: 15px !important; font-weight: 700 !important; }
    h4 { color: #64B5F6 !important; font-size: 1.1rem !important; font-weight: 700 !important; }
    
    p { color: #ffffff !important; font-size: 1rem !important; }
    li { color: #ffffff !important; font-size: 1rem !important; }
    
    .warning-box { background: #3d2f00 !important; border-left: 5px solid #FF9800; padding: 16px; border-radius: 8px; color: #ffffff !important; }
    .safety-box { background: #3d1a1a !important; border-left: 5px solid #F44336; padding: 16px; border-radius: 8px; color: #ffffff !important; }
    .success-box { background: #1a3d1a !important; border-left: 5px solid #4CAF50; padding: 16px; border-radius: 8px; color: #ffffff !important; }
    
    pre { 
        background-color: #1a1a1a !important; color: #ffffff !important; padding: 16px !important; 
        border-radius: 6px; border: 1px solid #444; border-left: 4px solid #1E88E5; overflow-x: auto;
        margin: 10px 0;
    }
    
    code { 
        background-color: #2a2a2a !important; color: #ff6b6b !important; 
        padding: 2px 6px; border-radius: 3px; font-family: 'Courier New', monospace; font-size: 0.95rem;
    }
    
    pre code {
        background-color: transparent !important; color: #ffffff !important; padding: 0; border-radius: 0;
    }
    
    .stExpander { border: 1px solid #444 !important; border-radius: 6px !important; background-color: #1a1a1a !important; }
    
    a { color: #64B5F6 !important; text-decoration: none; font-weight: 600; }
    a:hover { color: #90CAF9 !important; text-decoration: underline; }
    
    [data-testid="stSidebar"] { background-color: #1a1a1a !important; }
    .stSidebar [data-testid="stMarkdownContainer"] { color: #ffffff !important; }
    [data-testid="stSidebar"] * { color: #ffffff !important; }
    
    table { border-collapse: collapse; width: 100%; margin: 20px 0; background-color: #1a1a1a; }
    th { background: linear-gradient(90deg, #1E88E5, #1565C0) !important; color: white !important; padding: 12px; text-align: left; font-weight: 600; }
    td { padding: 10px 12px; border-bottom: 1px solid #444; color: #ffffff !important; background: #1a1a1a; }
    tr:hover { background-color: #2a2a2a !important; }
    
    /* Streamlit input fields */
    .stTextInput>div>div>input { background-color: #1a1a1a !important; color: #ffffff !important; }
    .stSelectbox>div>div>select { background-color: #1a1a1a !important; color: #ffffff !important; }
    .stTextArea>div>div>textarea { background-color: #1a1a1a !important; color: #ffffff !important; }
    
    /* Chat input */
    [data-testid="stChatInput"] { background-color: #1a1a1a !important; }
    [data-testid="stChatInput"] textarea { background-color: #1a1a1a !important; color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)



def init_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "client" not in st.session_state:
        st.session_state.client = get_client()
    if "current_project_id" not in st.session_state:
        st.session_state.current_project_id = None
    if "current_conversation_id" not in st.session_state:
        st.session_state.current_conversation_id = None
    if "db_initialized" not in st.session_state:
        st.session_state.db_initialized = False
    if "view_mode" not in st.session_state:
        st.session_state.view_mode = "chat"
    if "selected_template" not in st.session_state:
        st.session_state.selected_template = None


def initialize_database():
    """Initialize the database if not already done."""
    if DB_AVAILABLE and not st.session_state.db_initialized:
        try:
            init_database()
            seed_default_templates()
            st.session_state.db_initialized = True
        except Exception as e:
            st.error(f"Database initialization error: {e}")




def parse_bom_from_response(response: str) -> list:
    """Extract BOM items from response text, with more flexible parsing."""
    bom_items = []
    
    # Keywords that indicate procedural steps, not components
    procedural_keywords = [
        'identify', 'determine', 'connect', 'insert', 'complete', 'use', 'open',
        'select', 'upload', 'test', 'operation', 'should', 'step', 'procedure',
        'instructions', 'follow', 'make sure', 'ensure', 'place', 'attach', 'click',
        'press', 'type', 'enter', 'navigate', 'go to', 'find', 'locate', 'check',
        'verify', 'confirm', 'ensure that', 'make certain'
    ]
    
    # Try to find a BOM section with more flexible matching
    bom_patterns = [
        r'(?:BOM|Bill of Materials|Components?|Parts? List|Materials? List|Required Components?)[\s:]*\n([\s\S]*?)(?=\n\n|\n#|\n\*\*[A-Z]|\n\*\*|$)',
        r'(?:Here (?:is|are) (?:the )?(?:required )?(?:components|parts|materials):?)\s*\n([\s\S]*?)(?=\n\n|\n#|\n\*\*[A-Z]|\n\*\*|$)',
        r'(?:You will need:?|Required:?|Components?:?|Parts?:?)\s*\n([\s\S]*?)(?=\n\n|\n#|\n\*\*[A-Z]|\n\*\*|$)'
    ]
    
    bom_section = None
    for pattern in bom_patterns:
        bom_section = re.search(pattern, response, re.IGNORECASE)
        if bom_section:
            break
    
    if bom_section:
        lines = bom_section.group(1).strip().split('\n')
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Remove list markers and numbering
            line = re.sub(r'^[-\*•|\d.]+[\s)]*', '', line).strip()
            
            # Skip if line contains procedural keywords (instructions, not components)
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in procedural_keywords):
                continue
            
            # Skip if line is too long (likely a description/instruction, not a component name)
            if len(line) > 80:
                continue
            
            # Skip if line contains colons followed by descriptions (e.g., "Component: description")
            if ':' in line and len(line.split(':')) > 2:
                continue
            
            # Try to extract quantity and component name
            qty = 1
            component = line
            
            # Pattern: "2x Resistor 10kΩ" or "Resistor 10kΩ x2"
            qty_match = re.search(r'(\d+)\s*[xX×]\s*(.+)', line)
            if qty_match:
                qty = int(qty_match.group(1))
                component = qty_match.group(2).strip()
            else:
                qty_match = re.search(r'(.+?)\s*[:\-–]\s*(\d+)', line)
                if qty_match:
                    component = qty_match.group(1).strip()
                    qty = int(qty_match.group(2))
            
            # Clean component name
            component = re.sub(r'^(connect|insert|attach|use|place|get|buy)\s+', '', component, flags=re.IGNORECASE)
            component = re.sub(r'\s+(to|on|in|with|for|the|a|an)\s+.*$', '', component, flags=re.IGNORECASE)
            component = component.strip(' -:•*')
            
            # Only add if it looks like a component name
            if component and len(component) > 2 and len(component) < 60:
                # Expanded list of component-related terms
                component_terms = [
                    'arduino', 'raspberry pi', 'esp', 'nodemcu', 'wemos', 'stm32', 'pic', 'avr',
                    'led', 'resistor', 'capacitor', 'inductor', 'transformer', 'diode', 'transistor',
                    'mosfet', 'ic', 'opamp', 'sensor', 'motor', 'servo', 'stepper', 'solenoid',
                    'relay', 'switch', 'button', 'potentiometer', 'trimmer', 'varistor', 'thermistor',
                    'crystal', 'oscillator', 'crystal oscillator', 'xtal', 'resonator',
                    'regulator', 'voltage regulator', 'ldo', 'buck', 'boost', 'buck-boost',
                    'display', 'lcd', 'oled', 'tft', '7-segment', '16x2', '20x4',
                    'battery', 'power supply', 'adapter', 'charger', 'bms', '18650',
                    'wire', 'cable', 'connector', 'header', 'pin', 'socket', 'terminal', 'jumper',
                    'breadboard', 'pcb', 'perfboard', 'stripboard', 'protoboard',
                    'module', 'shield', 'hat', 'breakout', 'adapter', 'converter',
                    'switch', 'button', 'keypad', 'joystick', 'rotary encoder', 'dip switch',
                    'sensor', 'temperature', 'humidity', 'pressure', 'gas', 'proximity', 'ir', 'ultrasonic',
                    'motor', 'servo', 'stepper', 'dc motor', 'ac motor', 'brushless', 'bldc',
                    'relay', 'solid state relay', 'ssr', 'optoisolator', 'optocoupler',
                    'power', 'supply', 'adapter', 'battery', 'solar panel', 'inverter',
                    'ic', 'microcontroller', 'mcu', 'mpu', 'cpu', 'gpu', 'fpga', 'cpld', 'dsp',
                    'memory', 'eeprom', 'flash', 'sd card', 'microsd', 'sram', 'dram',
                    'wireless', 'wifi', 'bluetooth', 'ble', 'zigbee', 'lora', 'rf', 'nfc', 'rfid',
                    'ethernet', 'usb', 'uart', 'i2c', 'spi', 'i2s', 'can', 'rs232', 'rs485',
                    'adc', 'dac', 'pwm', 'timer', 'counter', 'rtc', 'watchdog', 'buzzer', 'speaker',
                    'heatsink', 'fan', 'cooler', 'thermal pad', 'thermal paste'
                ]
                
                # Also consider anything that looks like a part number
                part_number_patterns = [
                    r'[A-Z]{1,3}\d{2,5}[A-Z]?',  # ABC123, ABC123A
                    r'[A-Z]{1,3}\d{2,5}[A-Z]?-\d+[A-Z]?',  # ABC123-45, ABC123-45A
                    r'[A-Z]{3,6}\d{3,5}[A-Z]?',  # Longer prefix like MAX, TPS, LM
                    r'\d{1,2}[A-Z]\d{2,3}[A-Z]?',  # 2N2222, 1N4148
                    r'[A-Z]{2,3}\d{3,4}[A-Z]?',  # BC547, 2N3904
                ]
                
                is_component = (
                    any(term in component.lower() for term in component_terms) or
                    any(re.search(pattern, component) for pattern in part_number_patterns) or
                    len(component.split()) <= 4
                )
                
                if is_component:
                    estimated_cost = estimate_component_cost(component)
                    bom_items.append({
                        "component": component,
                        "quantity": qty,
                        "estimated_cost": estimated_cost
                    })
    
    return bom_items


def estimate_component_cost(component: str) -> float:
    """Estimate cost for common components in Indian Rupees (Rs) - Actual Indian market prices."""
    component_lower = component.lower()
    
    # Actual Indian market prices (based on Robu.in, Amazon India, local electronics stores)
    cost_estimates = {
        'resistor': 2.00,           # Rs 2 per piece (often sold in packs)
        'capacitor': 3.00,           # Rs 3 per piece
        'inductor': 15.00,           # Rs 15
        'led': 3.00,                 # Rs 3 per LED (very cheap in India)
        'diode': 5.00,               # Rs 5
        'transistor': 8.00,          # Rs 8
        'mosfet': 25.00,             # Rs 25
        'arduino uno': 350.00,      # Rs 350 (clone boards are common and cheaper)
        'arduino nano': 250.00,      # Rs 250
        'arduino mega': 600.00,      # Rs 600
        'esp32': 280.00,            # Rs 280
        'esp8266': 180.00,          # Rs 180
        'raspberry pi': 3500.00,     # Rs 3500
        'raspberry pi pico': 250.00, # Rs 250
        'stm32': 400.00,            # Rs 400
        'atmega': 150.00,           # Rs 150
        'voltage regulator': 15.00, # Rs 15
        '7805': 12.00,              # Rs 12
        '7812': 12.00,              # Rs 12
        'lm317': 18.00,             # Rs 18
        'l298n': 180.00,            # Rs 180
        'l293d': 120.00,            # Rs 120
        'a4988': 100.00,            # Rs 100
        'drv8825': 150.00,          # Rs 150
        'relay': 80.00,             # Rs 80
        'motor': 200.00,            # Rs 200
        'servo': 180.00,            # Rs 180
        'stepper': 600.00,          # Rs 600
        'dht11': 80.00,             # Rs 80
        'dht22': 180.00,            # Rs 180
        'ds18b20': 120.00,          # Rs 120
        'bme280': 280.00,           # Rs 280
        'bmp280': 150.00,           # Rs 150
        'hc-sr04': 80.00,           # Rs 80
        'pir': 100.00,              # Rs 100
        'ldr': 5.00,                # Rs 5
        'potentiometer': 15.00,     # Rs 15
        'push button': 3.00,        # Rs 3
        'switch': 8.00,              # Rs 8
        'lcd 16x2': 200.00,         # Rs 200
        'oled': 280.00,             # Rs 280
        'display': 350.00,          # Rs 350
        'battery': 150.00,          # Rs 150
        'power supply': 400.00,      # Rs 400
        'breadboard': 120.00,       # Rs 120
        'pcb': 200.00,              # Rs 200
        'wire': 2.00,               # Rs 2 per wire
        'jumper': 1.00,              # Rs 1 per jumper wire (sold in packs)
        'header': 8.00,              # Rs 8
        'connector': 12.00,         # Rs 12
        'crystal': 10.00,           # Rs 10
        'oscillator': 25.00,        # Rs 25
        'op-amp': 15.00,           # Rs 15
        'lm358': 12.00,            # Rs 12
        'ne555': 8.00,             # Rs 8
        'ic': 30.00,               # Rs 30
    }
    
    for key, cost in cost_estimates.items():
        if key in component_lower:
            return cost
    
    return 50.00  # Default price in Rs


def display_bom_table(bom_items: list):
    """Display Components table with prices in Indian Rupees."""
    if not bom_items:
        return
    
        
    total_cost = 0
    table_data = []
    
    for item in bom_items:
        line_total = item['quantity'] * item['estimated_cost']
        total_cost += line_total
        
        # Show quantity if more than 1, otherwise just show component name
        component_name = item['component']
        if item['quantity'] > 1:
            component_name = f"{item['component']} (x{item['quantity']})"
        
        table_data.append({
            "Component": component_name,
            "Price (Rs)": f"Rs {line_total:.2f}"
        })
    
    st.table(table_data)
    st.markdown(f"**Total Cost: Rs {total_cost:.2f}**")
    st.caption("Note: Prices are estimates in Indian Rupees and may vary by supplier and location.")


def parse_and_display_response(response: str, save_to_db: bool = False, 
                               conversation_id: int = None, message_id: int = None):
    """
    Parse the AI response and display it with proper formatting.
    Handles BOM parsing and cost estimation.
    """
    st.markdown(f'<div class="response-box">{response}</div>', unsafe_allow_html=True)
    
    bom_items = parse_bom_from_response(response)
    if bom_items:
        st.markdown('<h3 style="color: #64B5F6; margin-top: 20px;">💰 Bill of Materials</h3>', unsafe_allow_html=True)
        display_bom_table(bom_items)


def render_template_browser():
    """Render the project templates browser."""
    st.markdown("### Project Templates")
    st.markdown("Quick-start your project with these pre-configured templates.")
    
    if not DB_AVAILABLE:
        st.warning("Database not available. Using basic templates.")
        basic_templates = [
            {"name": "LED Blinker", "category": "Basic", "icon": "💡", 
             "prompt_template": "Design an LED blinker circuit with Arduino Uno"},
            {"name": "Temperature Sensor", "category": "IoT", "icon": "🌡️",
             "prompt_template": "Design a temperature monitoring system with ESP32 and DHT22"},
            {"name": "Motor Control", "category": "Motors", "icon": "⚙️",
             "prompt_template": "Design a DC motor speed control circuit with L298N driver"},
        ]
        templates = basic_templates
    else:
        templates = get_templates()
    
    if not templates:
        st.info("No templates available yet.")
        return None
    
    categories = {}
    for t in templates:
        cat = t.get('category', 'Other')
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(t)
    
    for category, cat_templates in categories.items():
        st.markdown(f"#### {category}")
        
        cols = st.columns(3)
        for idx, template in enumerate(cat_templates):
            with cols[idx % 3]:
                icon = template.get('icon', '🔧')
                name = template.get('name', 'Template')
                
                if st.button(f"{icon} {name}", key=f"template_{template.get('id', idx)}_{name}"):
                    return template
    
    return None


def render_template_form(template: dict):
    """Render form for template parameters."""
    st.markdown(f"### {template.get('icon', '🔧')} {template.get('name', 'Template')}")
    st.markdown(template.get('description', ''))
    
    prompt_template = template.get('prompt_template', '')
    
    placeholders = re.findall(r'\{(\w+)\}', prompt_template)
    
    if not placeholders:
        return prompt_template
    
    st.markdown("#### Configure Parameters")
    
    param_values = {}
    for placeholder in placeholders:
        label = placeholder.replace('_', ' ').title()
        
        default_values = {
            'microcontroller': ['Arduino Uno', 'Arduino Nano', 'ESP32', 'ESP8266', 'STM32', 'Raspberry Pi Pico'],
            'driver': ['L298N', 'L293D', 'A4988', 'DRV8825', 'TB6600'],
            'sensor': ['DHT11', 'DHT22', 'DS18B20', 'BME280', 'BMP280', 'LM35'],
            'display': ['LCD 16x2', 'LCD 20x4', 'OLED 0.96"', 'OLED 1.3"', '7-Segment'],
            'communication': ['WiFi', 'Bluetooth', 'LoRa', 'Zigbee', 'RF 433MHz'],
            'storage': ['SD Card', 'EEPROM', 'SPIFFS', 'Cloud'],
            'platform': ['ThingSpeak', 'Blynk', 'Firebase', 'AWS IoT', 'Custom Server'],
            'type': ['Linear', 'Switching', 'Bipolar', 'Unipolar'],
        }
        
        if placeholder.lower() in default_values:
            param_values[placeholder] = st.selectbox(
                label, 
                default_values[placeholder.lower()],
                key=f"param_{placeholder}"
            )
        elif 'voltage' in placeholder.lower():
            param_values[placeholder] = st.number_input(
                label, value=5.0, min_value=0.0, max_value=48.0, step=0.1,
                key=f"param_{placeholder}"
            )
        elif 'current' in placeholder.lower():
            param_values[placeholder] = st.number_input(
                label, value=1.0, min_value=0.0, max_value=20.0, step=0.1,
                key=f"param_{placeholder}"
            )
        elif 'frequency' in placeholder.lower():
            param_values[placeholder] = st.number_input(
                label, value=1.0, min_value=0.1, max_value=1000.0, step=0.1,
                key=f"param_{placeholder}"
            )
        elif 'threshold' in placeholder.lower():
            param_values[placeholder] = st.number_input(
                label, value=30, min_value=0, max_value=100,
                key=f"param_{placeholder}"
            )
        elif 'interval' in placeholder.lower():
            param_values[placeholder] = st.number_input(
                label + " (minutes)", value=5, min_value=1, max_value=60,
                key=f"param_{placeholder}"
            )
        elif 'steps' in placeholder.lower():
            param_values[placeholder] = st.selectbox(
                label, [200, 400, 1600, 3200],
                key=f"param_{placeholder}"
            )
        else:
            param_values[placeholder] = st.text_input(
                label, value="",
                key=f"param_{placeholder}"
            )
    
    if st.button("Generate Project", type="primary"):
        try:
            filled_prompt = prompt_template.format(**param_values)
            return filled_prompt
        except KeyError as e:
            st.error(f"Missing parameter: {e}")
    
    return None


def render_projects_sidebar():
    """Render project management in sidebar."""
    if not DB_AVAILABLE:
        return
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Projects")
    
    with st.sidebar.expander("Manage Projects", expanded=False):
        new_project_name = st.text_input("New Project Name", key="new_project_name")
        if st.button("Create Project") and new_project_name:
            project_id = create_project(new_project_name)
            st.session_state.current_project_id = project_id
            conversation_id = create_conversation(project_id, "New Conversation")
            st.session_state.current_conversation_id = conversation_id
            st.session_state.messages = []
            st.rerun()
        
        projects = get_projects()
        if projects:
            project_options = {p['name']: p['id'] for p in projects}
            selected_project = st.selectbox(
                "Load Project",
                options=list(project_options.keys()),
                key="project_selector"
            )
            
            if st.button("Load"):
                project_id = project_options[selected_project]
                st.session_state.current_project_id = project_id
                
                conversations = get_conversations(project_id)
                if conversations:
                    st.session_state.current_conversation_id = conversations[0]['id']
                    messages = get_messages(conversations[0]['id'])
                    st.session_state.messages = [
                        {"role": m['role'], "content": m['content']}
                        for m in messages
                    ]
                else:
                    conversation_id = create_conversation(project_id, "New Conversation")
                    st.session_state.current_conversation_id = conversation_id
                    st.session_state.messages = []
                
                st.rerun()


def render_sidebar():
    """Render the sidebar with controls and information."""
    with st.sidebar:
        st.markdown(f"## ⚡ {APP_TITLE}")
        st.markdown(APP_DESCRIPTION)
        
        st.divider()
        
        if not st.session_state.client.is_configured():
            st.error("API key not configured. Please add GROQ_API_KEY to your .env file.")
        else:
            st.success("API Connected")
        
        st.divider()
        
        view_mode = st.radio(
            "Mode",
            ["Chat", "Templates"],
            horizontal=True,
            key="view_mode_radio"
        )
        st.session_state.view_mode = view_mode.lower()
        
        st.divider()
        
        if st.session_state.view_mode == "chat":
            st.markdown("### Quick Examples")
            
            example_prompts = [
                "Design an LED blinker circuit with Arduino",
                "Create a temperature sensor project with ESP32",
                "Design a 5V to 3.3V voltage regulator circuit",
                "Build a motor driver circuit with L298N",
                "Create a soil moisture sensor for IoT",
            ]
            
            for prompt in example_prompts:
                if st.button(prompt, key=f"example_{hash(prompt)}"):
                    return prompt
        
        st.divider()
        
        if st.button("Clear Conversation", type="secondary"):
            st.session_state.messages = []
            st.session_state.generated_schematics = []
            st.rerun()
        
        render_projects_sidebar()
        
        st.divider()
        
        st.markdown("### Capabilities")
        st.markdown("""
        - Arduino, ESP32, STM32, RPi code
        - Circuit schematics (text + visual)
        - PCB layouts & wiring diagrams
        - BOM & cost estimation
        - Safety analysis & warnings
        - MATLAB & Verilog support
        """)
        
        return None


def main():
    """Main application function."""
    init_session_state()
    initialize_database()
    
    example_prompt = render_sidebar()
    
    st.markdown(f'<div class="main-header">⚡ {APP_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{APP_SUBTITLE}</div>', unsafe_allow_html=True)
    
    if st.session_state.view_mode == "templates":
        selected_template = render_template_browser()
        
        if selected_template:
            st.session_state.selected_template = selected_template
        
        if st.session_state.selected_template:
            st.divider()
            generated_prompt = render_template_form(st.session_state.selected_template)
            
            if generated_prompt:
                st.session_state.view_mode = "chat"
                st.session_state.selected_template = None
                st.session_state.messages.append({"role": "user", "content": generated_prompt})
                st.rerun()
        
        return
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                parse_and_display_response(message["content"])
            else:
                st.markdown(message["content"])
    
    user_input = None
    
    if example_prompt:
        user_input = example_prompt
    else:
        user_input = st.chat_input("Describe your electrical/electronics project or ask a question...")
    
    uploaded_file = st.sidebar.file_uploader(
        "Upload code or schematic for review",
        type=["txt", "ino", "cpp", "c", "h", "py", "v", "vhd", "m"],
        help="Upload Arduino, C/C++, Python, Verilog, VHDL, or MATLAB files"
    )
    
    if uploaded_file:
        file_content = uploaded_file.read().decode("utf-8")
        file_prompt = f"Please review and analyze this code:\n\nFilename: {uploaded_file.name}\n\n```\n{file_content}\n```"
        
        if st.sidebar.button("Analyze Uploaded File"):
            user_input = file_prompt
    
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        message_id = None
        if DB_AVAILABLE and st.session_state.current_conversation_id:
            try:
                message_id = add_message(st.session_state.current_conversation_id, "user", user_input)
            except Exception:
                pass
        
        with st.chat_message("user"):
            st.markdown(user_input)
        
        with st.chat_message("assistant"):
            conversation_history = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages[:-1]
            ]
            
            with st.spinner("Analyzing your request..."):
                response_placeholder = st.empty()
                full_response = ""
                
                for chunk in st.session_state.client.chat_stream(user_input, conversation_history):
                    full_response += chunk
                    response_placeholder.markdown(full_response + "▌")
                
                response_placeholder.empty()
            
            assistant_message_id = None
            if DB_AVAILABLE and st.session_state.current_conversation_id:
                try:
                    assistant_message_id = add_message(
                        st.session_state.current_conversation_id, 
                        "assistant", 
                        full_response
                    )
                except Exception:
                    pass
            
            parse_and_display_response(
                full_response, 
                save_to_db=True,
                conversation_id=st.session_state.current_conversation_id,
                message_id=assistant_message_id
            )
            
            st.session_state.messages.append({"role": "assistant", "content": full_response})


if __name__ == "__main__":
    main()
