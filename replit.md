# INTELLICT AI

An intelligent Electrical & Electronics Engineering AI Assistant built with Streamlit and powered by OpenRouter's Qwen3 Coder model.

## Overview

INTELLICT AI helps users design complete electrical, embedded, and IoT projects end-to-end. It can generate working code, create circuit schematics, produce wiring diagrams, and provide comprehensive engineering guidance.

## Project Architecture

```
├── app.py                 # Main Streamlit application with chat UI and templates
├── config.py              # Configuration and system prompts
├── openrouter_client.py   # OpenRouter API integration with streaming
├── schemdraw_utils.py     # Circuit diagram generation with security validation
├── database.py            # PostgreSQL database operations for persistence
├── .streamlit/
│   └── config.toml        # Streamlit server configuration
└── pyproject.toml         # Python dependencies
```

## Key Features

### Core Functionality
- **Multi-Platform Code Generation**: Arduino, ESP32, STM32, Raspberry Pi, Python, MATLAB, Verilog, Embedded C
- **Circuit Schematics**: Text-based pin-to-pin descriptions and visual Schemdraw diagrams
- **Structured Outputs**: Project Overview, Schematic, Code, Build Steps, BOM, Explanation, Safety Notes
- **File Upload**: Review and analyze uploaded code files
- **Streaming Responses**: Real-time AI response streaming
- **Safety Analysis**: Automatic detection of unsafe designs with warnings

### Enhanced Features (Phase 2)
- **Project Persistence**: Save and load projects/conversations using PostgreSQL
- **Schematic Export**: Download circuit diagrams in PNG and SVG formats
- **BOM Cost Estimation**: Automatic component cost estimation from parsed BOM
- **Project Templates**: Quick-start templates for motor control, IoT sensors, power supplies

## Dependencies

- streamlit - Web UI framework
- httpx - HTTP client for API calls
- schemdraw - Circuit schematic generation
- matplotlib - Rendering support for schemdraw
- Pillow - Image processing
- python-dotenv - Environment variable management
- psycopg2-binary - PostgreSQL database connectivity

## Configuration

### Required Environment Variables

- `OPENROUTER_API_KEY` - Your OpenRouter API key for accessing Qwen3 Coder model
- `DATABASE_URL` - PostgreSQL connection string (auto-configured by Replit)

### Model Configuration

- Provider: OpenRouter
- Model: `qwen/qwen3-coder:free` (Qwen3 Coder 480B A35B)

## Database Schema

### Tables
- **projects**: Store user projects with name and description
- **conversations**: Chat sessions within projects
- **messages**: Individual chat messages (user/assistant)
- **schematics**: Generated circuit diagrams with code and images
- **project_templates**: Pre-configured templates for common projects

## Running the Application

```bash
streamlit run app.py --server.port 5000
```

## Recent Changes

- **2025-11-29**: Phase 2 features implemented
  - PostgreSQL database integration for persistent storage
  - SVG export for circuit schematics
  - BOM cost estimation with component price database
  - Project templates system with 12+ templates across categories
  - Template parameter forms with smart defaults

- **2025-11-29**: Initial implementation with full feature set
  - Streamlit chat interface with conversation history
  - OpenRouter integration with streaming support
  - Schemdraw code extraction and secure execution
  - File upload for code review
  - Quick example prompts in sidebar

## Technical Notes

- **Security**: Schemdraw code execution uses AST-based validation to prevent code injection
- **Streaming**: Real-time response streaming for better user experience
- **Templates**: Parameterized templates with smart defaults for component selection
- **Cost Estimation**: Built-in component price database for BOM cost calculation
- **Database**: Automatic initialization and template seeding on first run
