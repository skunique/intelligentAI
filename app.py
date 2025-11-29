"""
INTELLICT AI - Streamlit Application
Intelligent Electrical & Electronics Engineering AI Assistant
"""

import streamlit as st
from io import BytesIO
import re

from config import APP_TITLE, APP_SUBTITLE, APP_DESCRIPTION
from openrouter_client import get_client
from schemdraw_utils import generate_schematic_from_response


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E88E5;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 1rem;
    }
    .stButton>button {
        width: 100%;
    }
    .code-block {
        background-color: #1e1e1e;
        border-radius: 8px;
        padding: 1rem;
    }
    .section-header {
        background: linear-gradient(90deg, #1E88E5 0%, #1565C0 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        margin: 1rem 0 0.5rem 0;
        font-weight: 600;
    }
    .warning-box {
        background-color: #FFF3E0;
        border-left: 4px solid #FF9800;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 4px 4px 0;
    }
    .safety-box {
        background-color: #FFEBEE;
        border-left: 4px solid #F44336;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 4px 4px 0;
    }
    .success-box {
        background-color: #E8F5E9;
        border-left: 4px solid #4CAF50;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 4px 4px 0;
    }
    div[data-testid="stChatMessage"] {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 0.5rem;
        margin: 0.5rem 0;
    }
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


def parse_and_display_response(response: str):
    """
    Parse the AI response and display it with proper formatting.
    Also handles Schemdraw code execution.
    """
    image_data, code_used, error = generate_schematic_from_response(response)
    
    if image_data:
        st.image(image_data, caption="Generated Circuit Schematic", use_container_width=True)
        st.session_state.generated_schematics.append(image_data)
        
        st.download_button(
            label="Download Schematic (PNG)",
            data=image_data,
            file_name="schematic.png",
            mime="image/png"
        )
    elif error:
        st.warning(f"Could not render schematic: {error}")
    
    st.markdown(response)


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
        
        st.divider()
        
        st.markdown("### Capabilities")
        st.markdown("""
        - Arduino, ESP32, STM32, RPi code
        - Circuit schematics (text + visual)
        - PCB layouts & wiring diagrams
        - BOM & component selection
        - Safety analysis & warnings
        - MATLAB & Verilog support
        """)
        
        return None


def main():
    """Main application function."""
    init_session_state()
    
    example_prompt = render_sidebar()
    
    st.markdown(f'<div class="main-header">⚡ {APP_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{APP_SUBTITLE}</div>', unsafe_allow_html=True)
    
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
            
            parse_and_display_response(full_response)
            
            st.session_state.messages.append({"role": "assistant", "content": full_response})


if __name__ == "__main__":
    main()
