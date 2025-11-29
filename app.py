"""
INTELLICT AI - Streamlit Application
Intelligent Electrical & Electronics Engineering AI Assistant
"""

import streamlit as st
from io import BytesIO
import re
import os

from config import APP_TITLE, APP_SUBTITLE, APP_DESCRIPTION
from openrouter_client import get_client
from schemdraw_utils import generate_schematic_from_response, execute_schemdraw_code_svg

try:
    from database import (
        init_database, seed_default_templates,
        create_project, get_projects, get_project, update_project, delete_project,
        create_conversation, get_conversations, get_conversation, update_conversation_title,
        add_message, get_messages, save_schematic, get_schematics,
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
    * { color: #1a1a1a !important; }
    
    .main-header {
        font-size: 3rem; font-weight: 800; background: linear-gradient(135deg, #1E88E5, #0D47A1);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
        margin: 30px 0 10px 0; text-align: center;
    }
    
    .sub-header { font-size: 1.3rem; color: #555 !important; text-align: center; margin-bottom: 30px; font-weight: 500; }
    
    .stButton>button { 
        background: linear-gradient(90deg, #1E88E5, #1565C0) !important; color: white !important; 
        font-weight: 600; border-radius: 8px !important; padding: 12px !important; border: none !important;
    }
    
    .stButton>button:hover { 
        background: linear-gradient(90deg, #1565C0, #0D47A1) !important; transform: translateY(-2px); 
        box-shadow: 0 4px 12px rgba(30, 136, 229, 0.4) !important;
    }
    
    .response-box {
        background: linear-gradient(135deg, #ffffff 0%, #f5f7fa 100%); padding: 25px !important; 
        border-radius: 12px; border-left: 5px solid #1E88E5; margin: 20px 0; 
        box-shadow: 0 2px 8px rgba(0,0,0,0.08) !important; line-height: 1.7;
    }
    
    div[data-testid="stChatMessage"] {
        background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%) !important; 
        border-radius: 12px !important; padding: 16px !important; margin: 12px 0 !important;
        border-left: 4px solid #1E88E5; box-shadow: 0 2px 6px rgba(0,0,0,0.06) !important;
    }
    
    h1 { color: #1E88E5 !important; font-size: 2rem !important; margin-top: 30px !important; font-weight: 700 !important; }
    h2 { color: #1E88E5 !important; font-size: 1.7rem !important; margin-top: 25px !important; font-weight: 700 !important; }
    h3 { color: #0D47A1 !important; font-size: 1.4rem !important; margin-top: 20px !important; font-weight: 700 !important; }
    
    .warning-box { background: #FFF3E0 !important; border-left: 5px solid #FF9800; padding: 16px; border-radius: 8px; color: #333 !important; }
    .safety-box { background: #FFEBEE !important; border-left: 5px solid #F44336; padding: 16px; border-radius: 8px; color: #333 !important; }
    .success-box { background: #E8F5E9 !important; border-left: 5px solid #4CAF50; padding: 16px; border-radius: 8px; color: #333 !important; }
    
    pre { 
        background-color: #272822 !important; color: #f8f8f2 !important; padding: 16px !important; 
        border-radius: 8px; border-left: 4px solid #1E88E5; overflow-x: auto;
    }
    
    code { 
        background-color: #f0f0f0 !important; color: #d32f2f !important; 
        padding: 2px 6px; border-radius: 4px; font-family: 'Courier New', monospace;
    }
    
    .stExpander { background: linear-gradient(135deg, #f5f7fa 0%, #ffffff 100%); border-radius: 8px !important; }
    
    a { color: #1E88E5 !important; text-decoration: none; font-weight: 600; }
    a:hover { color: #0D47A1 !important; text-decoration: underline; }
    
    .sidebar .stMarkdown { padding: 15px; }
    .sidebar .stButton > button { width: 100% !important; margin: 8px 0; }
    
    table { border-collapse: collapse; width: 100%; margin: 20px 0; }
    th { background: linear-gradient(90deg, #1E88E5, #1565C0) !important; color: white !important; padding: 14px; text-align: left; font-weight: 600; }
    td { padding: 12px; border-bottom: 1px solid #e0e0e0; color: #1a1a1a !important; }
    tr:hover { background-color: #f5f7fa !important; }
</style>
""", unsafe_allow_html=True)



def init_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "client" not in st.session_state:
        st.session_state.client = get_client()
    if "generated_schematics" not in st.session_state:
        st.session_state.generated_schematics = []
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


def remove_schemdraw_code_from_response(response: str) -> str:
    """Remove all schemdraw code blocks from response for clean display."""
    # Remove all code blocks that contain schemdraw imports
    response = re.sub(r'```(?:python)?.*?import schemdraw.*?```', '', response, flags=re.DOTALL | re.IGNORECASE)
    response = re.sub(r'```(?:python)?.*?from schemdraw.*?```', '', response, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove schemdraw code sections with headers
    response = re.sub(r'(?:SCHEMDRAW|Schemdraw|schemdraw)\s*(?:CODE|Code|code)[:\s]*\n+```.*?```', '', response, flags=re.DOTALL | re.IGNORECASE)
    response = re.sub(r'(?:SCHEMDRAW|Schemdraw|schemdraw)\s*(?:Python|python|Code|CODE)[:\s]*\n+```.*?```', '', response, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove any remaining python code blocks with import statements
    response = re.sub(r'```python\s*\n.*?import .*?```', '', response, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove lines mentioning code generation or execution
    response = re.sub(r'^.*?(?:schemdraw|draw the circuit|generate.*?code).*?$\n?', '', response, flags=re.MULTILINE | re.IGNORECASE)
    
    # Clean up extra whitespace and empty lines
    response = re.sub(r'\n\n\n+', '\n\n', response)
    response = re.sub(r'\n\s*\n\s*\n', '\n\n', response)
    response = response.strip()
    
    return response


def parse_bom_from_response(response: str) -> list:
    """Extract BOM items from response text."""
    bom_items = []
    
    bom_section = re.search(r'(?:BOM|Bill of Materials|Components?)[\s:]*\n(.*?)(?:\n\n|\n#|\n\*\*[A-Z]|$)', 
                           response, re.IGNORECASE | re.DOTALL)
    
    if bom_section:
        lines = bom_section.group(1).strip().split('\n')
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            line = re.sub(r'^[-*•|\d.]+\s*', '', line)
            
            qty_match = re.search(r'(\d+)\s*[xX×]\s*(.+)', line)
            if qty_match:
                qty = int(qty_match.group(1))
                component = qty_match.group(2).strip()
            else:
                qty_match = re.search(r'(.+?)\s*[:\-–]\s*(\d+)', line)
                if qty_match:
                    component = qty_match.group(1).strip()
                    qty = int(qty_match.group(2))
                else:
                    qty = 1
                    component = line
            
            if component and len(component) > 2:
                estimated_cost = estimate_component_cost(component)
                bom_items.append({
                    "component": component,
                    "quantity": qty,
                    "estimated_cost": estimated_cost
                })
    
    return bom_items


def estimate_component_cost(component: str) -> float:
    """Estimate cost for common components."""
    component_lower = component.lower()
    
    cost_estimates = {
        'resistor': 0.05,
        'capacitor': 0.10,
        'inductor': 0.25,
        'led': 0.15,
        'diode': 0.20,
        'transistor': 0.30,
        'mosfet': 0.80,
        'arduino uno': 12.00,
        'arduino nano': 8.00,
        'arduino mega': 18.00,
        'esp32': 8.00,
        'esp8266': 5.00,
        'raspberry pi': 35.00,
        'raspberry pi pico': 4.00,
        'stm32': 10.00,
        'atmega': 3.00,
        'voltage regulator': 0.50,
        '7805': 0.40,
        '7812': 0.40,
        'lm317': 0.60,
        'l298n': 4.00,
        'l293d': 2.50,
        'a4988': 2.00,
        'drv8825': 3.00,
        'relay': 1.50,
        'motor': 5.00,
        'servo': 4.00,
        'stepper': 12.00,
        'dht11': 2.00,
        'dht22': 4.00,
        'ds18b20': 2.50,
        'bme280': 5.00,
        'bmp280': 3.00,
        'hc-sr04': 2.00,
        'pir': 2.00,
        'ldr': 0.20,
        'potentiometer': 0.50,
        'push button': 0.15,
        'switch': 0.30,
        'lcd 16x2': 5.00,
        'oled': 6.00,
        'display': 8.00,
        'battery': 3.00,
        'power supply': 10.00,
        'breadboard': 4.00,
        'pcb': 5.00,
        'wire': 0.10,
        'jumper': 0.05,
        'header': 0.20,
        'connector': 0.30,
        'crystal': 0.40,
        'oscillator': 0.80,
        'op-amp': 0.50,
        'lm358': 0.40,
        'ne555': 0.35,
        'ic': 1.00,
    }
    
    for key, cost in cost_estimates.items():
        if key in component_lower:
            return cost
    
    return 1.00


def display_bom_table(bom_items: list):
    """Display BOM with cost estimates."""
    if not bom_items:
        return
    
    st.markdown("### Bill of Materials (Estimated Costs)")
    
    total_cost = 0
    table_data = []
    
    for item in bom_items:
        line_total = item['quantity'] * item['estimated_cost']
        total_cost += line_total
        table_data.append({
            "Component": item['component'],
            "Qty": item['quantity'],
            "Unit Cost ($)": f"${item['estimated_cost']:.2f}",
            "Line Total ($)": f"${line_total:.2f}"
        })
    
    st.table(table_data)
    st.markdown(f"**Estimated Total Cost: ${total_cost:.2f}**")
    st.caption("Note: Prices are estimates and may vary by supplier and location.")


def parse_and_display_response(response: str, save_to_db: bool = False, 
                               conversation_id: int = None, message_id: int = None):
    """
    Parse the AI response and display it with proper formatting.
    Also handles Schemdraw code execution and BOM parsing.
    """
    image_data, code_used, error = generate_schematic_from_response(response)
    
    if image_data:
        st.markdown('<div style="margin: 20px 0;"><h3 style="color: #1E88E5;">⚡ Circuit Schematic</h3></div>', unsafe_allow_html=True)
        st.image(image_data, use_container_width=True)
        st.session_state.generated_schematics.append({
            'png': image_data,
            'code': code_used
        })
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                label="📥 Download PNG",
                data=image_data,
                file_name="schematic.png",
                mime="image/png",
                key=f"png_download_{len(st.session_state.generated_schematics)}"
            )
        
        with col2:
            if code_used:
                svg_data, svg_error = execute_schemdraw_code_svg(code_used)
                if svg_data:
                    st.download_button(
                        label="📥 Download SVG",
                        data=svg_data,
                        file_name="schematic.svg",
                        mime="image/svg+xml",
                        key=f"svg_download_{len(st.session_state.generated_schematics)}"
                    )
        
        st.divider()
        
        if save_to_db and DB_AVAILABLE and conversation_id and message_id:
            try:
                save_schematic(conversation_id, message_id, code_used, image_data, 'png')
            except Exception as e:
                pass
                
    elif error:
        st.warning(f"Could not render schematic: {error}")
    
    # Remove schemdraw code from display
    cleaned_response = remove_schemdraw_code_from_response(response)
    
    st.markdown(f'<div class="response-box">{cleaned_response}</div>', unsafe_allow_html=True)
    
    bom_items = parse_bom_from_response(response)
    if bom_items:
        st.markdown('<h3 style="color: #1E88E5; margin-top: 20px;">💰 Bill of Materials (BOM)</h3>', unsafe_allow_html=True)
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
            st.error("API key not configured. Please add OPENROUTER_API_KEY to secrets.")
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
