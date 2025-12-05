## Frontend – INTELLICT AI (Streamlit UI)

Frontend package that exposes the Streamlit entrypoint for the INTELLICT AI assistant and wires it to the backend services.

### Files and Responsibilities

- **`__init__.py`**
  - Marks this directory as a Python package so it can be imported as `frontend.*` if needed.

- **`app.py`**
  - Acts as the **main entrypoint** for running the app with Streamlit:
    - This is the file you point Streamlit at:
      ```bash
      streamlit run frontend/app.py
      ```
  - What it imports:
    - `backend.config`:
      - `APP_TITLE`, `APP_SUBTITLE`, `APP_DESCRIPTION` for display in the UI.
    - `backend.groq_client.get_client`:
      - Ensures the Groq client is available to the legacy `app.py` implementation.
    - `from app import main`:
      - Reuses the existing, feature‑rich Streamlit UI defined in the root‑level `app.py`.
      - Keeps all the chat UI, templates browser, BOM parsing, and project management logic in one place while providing a clean entrypoint in `frontend/`.
  - `if __name__ == "__main__": main()`:
    - Allows you to run the module directly with Python as well (useful for debugging), but in normal usage you run it via Streamlit.

### High-Level Frontend Flow

1. **Streamlit starts `frontend/app.py`**.
2. `frontend/app.py` imports configuration and client factories from `backend`.
3. It then delegates to the `main()` function in the root `app.py`, which:
   - Initializes session state and the database (via backend).
   - Renders the sidebar (API status, examples, project selector).
   - Handles chat input, templates mode, file upload analysis, and streaming responses from the model.
4. The user interacts entirely through the Streamlit UI, while all heavy lifting (Groq LLM calls, DB operations) is handled by the backend package.


