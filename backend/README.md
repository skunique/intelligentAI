## Backend – INTELLICT AI

Backend package providing configuration, database access, and Groq LLM integration for the INTELLICT AI Streamlit app.

### Files and Responsibilities

- **`__init__.py`**
  - Marks this directory as a Python package so it can be imported as `backend.*`.

- **`config.py`**
  - Loads environment variables using `python-dotenv` (`GROQ_API_KEY`, etc.).
  - Defines constants:
    - `GROQ_API_KEY`, `GROQ_API_URL`, `MODEL_NAME`.
    - `SYSTEM_PROMPT`: long, detailed system message that:
      - Restricts schematics to **text-based, pin-to-pin** descriptions only (no images).
      - Defines output sections (PROJECT OVERVIEW, SCHEMATIC, CODE, STEPS TO BUILD, BOM, EXPLANATION, SAFETY NOTES).
      - Enforces safety, non‑hallucination of electrical parameters, and an analysis-first workflow.
  - Exposes UI metadata:
    - `APP_TITLE`, `APP_SUBTITLE`, `APP_DESCRIPTION` used by the Streamlit UI.

- **`groq_client.py`**
  - Wraps the Groq Chat Completions API for the chosen model.
  - **Core pieces:**
    - `GroqClient`:
      - Reads config from `config.py` (API key, URL, model, system prompt).
      - `is_configured()`: returns `True` if an API key is present.
      - `_get_headers()`: builds HTTP headers (Authorization, Content-Type).
      - `_build_messages(user_message, conversation_history)`: prepends the `SYSTEM_PROMPT` as a system message and appends prior messages.
      - `chat(...)`: non‑streaming call – sends the full payload, returns the model’s text or an error message string.
      - `chat_stream(...)`: streaming call – uses `httpx.Client.stream` to yield chunks of text via an SSE-style protocol; yields user‑friendly error strings on failure.
    - `get_client(...)`: small factory that returns a configured `GroqClient`.
  - All HTTP timeouts and error codes (401, 429, generic HTTP error) are handled and translated into human‑readable messages.

- **`database.py`**
  - Provides **PostgreSQL persistence** for:
    - Projects
    - Conversations
    - Messages
    - Project templates
  - Uses `psycopg2` and a `@contextmanager` (`get_db_connection`) to safely open/close connections.
  - **Schema initialization (`init_database`)**:
    - `projects`: name, description, timestamps.
    - `conversations`: linked to `projects`, with title and timestamps.
    - `messages`: linked to `conversations`, stores role (`user` / `assistant`) and content.
    - `project_templates`: stores reusable template definitions (name, category, description, prompt template, icon).
  - **CRUD helpers** (all return plain Python dicts / IDs):
    - Projects: `create_project`, `get_projects`, `get_project`, `update_project`, `delete_project`.
    - Conversations: `create_conversation`, `get_conversations`, `get_conversation`, `update_conversation_title`.
    - Messages: `add_message`, `get_messages`.
    - Templates: `create_template`, `get_templates`, `get_template`, `seed_default_templates`.
  - **`seed_default_templates()`**:
    - Inserts a curated set of common E&E / IoT project templates (LED blinker, motor control, sensors, power supplies, IoT nodes, etc.) when the `project_templates` table is empty.
    - Each template has a `prompt_template` with placeholders (e.g. `{microcontroller}`, `{driver}`, `{voltage}`) that the UI later fills in.

### How the Backend Fits Together

1. **App startup**:
   - Streamlit UI imports `backend.config` for titles/descriptions and uses `get_client()` from `groq_client.py`.
   - On first load, the UI calls `init_database()` and `seed_default_templates()` if the database is reachable.

2. **During a chat**:
   - The UI builds `conversation_history` from the `messages` table via `get_messages(...)`.
   - `GroqClient.chat_stream(...)` is called with the user prompt and history.
   - Streams the assistant’s text back into the UI.
   - Messages are persisted via `add_message(...)` so you can reload projects/conversations later.

3. **Templates flow**:
   - The sidebar or templates view calls `get_templates(...)` to list pre‑seeded or user‑created templates.
   - When the user fills parameters, the resulting filled prompt is sent to the model and stored in the DB like any other conversation.


