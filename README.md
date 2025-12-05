## INTELLICT AI – Electrical & Electronics Engineering Assistant

An AI-powered assistant for designing complete electrical, embedded, and IoT projects.  
The app is built with **Streamlit** for the frontend and a small **backend** package for configuration, database access, and Groq LLM integration.

### Project Structure

- **`frontend/`** – UI and presentation
  - `app.py` – Streamlit entrypoint (run this file with Streamlit)
- **`backend/`** – Core services and configuration
  - `config.py` – System prompt and app metadata
  - `database.py` – PostgreSQL persistence (projects, conversations, schematics, templates)
  - `groq_client.py` – Groq API client for LLM integration
- **Root files**
  - `app.py` – Legacy UI implementation still used by `frontend/app.py`
  - `requirements.txt` – Python dependencies

### Setup

1. **Create & activate virtual environment (optional if you already use `venv/`):**

```bash
python -m venv venv
venv\Scripts\activate  # on Windows
```

2. **Install dependencies:**

```bash
pip install -r requirements.txt
```

3. **Configure environment variables:**

- Set `GROQ_API_KEY` (and optional `DATABASE_URL` for PostgreSQL) in a `.env` file or your shell.

### Running the App

From the project root:

```bash
venv\Scripts\activate        # if not already active
streamlit run frontend/app.py
```

Then open `http://localhost:8501` in your browser.

### Notes

- The original `app.py` is kept as the main UI implementation; `frontend/app.py` simply wires it to the new `backend` package.
- Database features require a valid `DATABASE_URL` (PostgreSQL). If the database is not available, the app will fall back to basic, non-persistent behavior where possible.


