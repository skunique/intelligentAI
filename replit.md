# INTELLICT AI

An intelligent Electrical & Electronics Engineering AI Assistant built with Streamlit and powered by OpenRouter's Qwen3 Coder model.

## Overview

INTELLICT AI helps users design complete electrical, embedded, and IoT projects end-to-end. It can generate working code, create circuit schematics, produce wiring diagrams, and provide comprehensive engineering guidance.

## Project Architecture

```
├── app.py                 # Main Streamlit application
├── config.py              # Configuration and system prompts
├── openrouter_client.py   # OpenRouter API integration
├── schemdraw_utils.py     # Circuit diagram generation utilities
├── .streamlit/
│   └── config.toml        # Streamlit server configuration
└── pyproject.toml         # Python dependencies
```

## Key Features

- **Multi-Platform Code Generation**: Arduino, ESP32, STM32, Raspberry Pi, Python, MATLAB, Verilog, Embedded C
- **Circuit Schematics**: Text-based pin-to-pin descriptions and visual Schemdraw diagrams
- **Structured Outputs**: Project Overview, Schematic, Code, Build Steps, BOM, Explanation, Safety Notes
- **File Upload**: Review and analyze uploaded code files
- **Streaming Responses**: Real-time AI response streaming
- **Safety Analysis**: Automatic detection of unsafe designs with warnings

## Dependencies

- streamlit - Web UI framework
- httpx - HTTP client for API calls
- schemdraw - Circuit schematic generation
- matplotlib - Rendering support for schemdraw
- Pillow - Image processing
- python-dotenv - Environment variable management

## Configuration

### Required Environment Variables

- `OPENROUTER_API_KEY` - Your OpenRouter API key for accessing Qwen3 Coder model

### Model Configuration

- Provider: OpenRouter
- Model: `qwen/qwen3-coder:free` (Qwen3 Coder 480B A35B)

## Running the Application

```bash
streamlit run app.py --server.port 5000
```

## Recent Changes

- **2025-11-29**: Initial implementation with full feature set
  - Streamlit chat interface with conversation history
  - OpenRouter integration with streaming support
  - Schemdraw code extraction and execution
  - File upload for code review
  - Quick example prompts in sidebar

## Technical Notes

- The application uses streaming responses for better UX
- Schemdraw code is extracted from AI responses and executed safely
- Circuit diagrams are rendered as PNG images with download option
- Conversation history is maintained in session state
