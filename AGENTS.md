# Repository Guidelines

## Project Structure

- `backend/main.py` defines FastAPI routes and serves the web UI. `backend/models/schemas.py` defines request and response contracts. `backend/services/` handles model calls, Selenium page parsing, and JSON history.
- `frontend/` contains the HTML, CSS, and vanilla JavaScript served by FastAPI. `desktop/` contains a PyQt6 client and its HTTP adapter, `api_client.py`. Both clients use the same API.
- For API changes, use `backend/main.py` and `backend/models/schemas.py` as the source of truth and update `docs.md` and affected clients. Read `backend/services/gemini_service.py` for prompts and retry behavior.
- For configuration and competitor URLs, use `backend/config.py`. Keep `env.example.txt` aligned with runtime settings. If present, `docs/` contains saved research materials and a historical Cursor export.

## Local Development and Builds

Run these commands from the project root with a Python virtual environment active.

- `python -m pip install -r requirements.txt` installs backend dependencies.
- `python run.py` starts the backend with reload. By default, the web UI is at `http://localhost:8000` and Swagger is at `/docs`.
- `python -m pip install -r desktop/requirements.txt` installs desktop dependencies. With the backend running, use `python desktop/main.py` in a separate terminal.
- `python desktop/build.py` packages the Windows client into `desktop/dist/CompetitorMonitor.exe`. The executable connects to a separately running backend.

For live checks, set the Gemini key and both model IDs in the root `.env` using `env.example.txt`. Website analysis requires Chrome and ChromeDriver. Follow `.gitignore` for credentials, local history, research materials, and build outputs.

## Coding Style and Verification

Use four-space indentation in Python and JavaScript. Follow `snake_case` for Python modules and functions, `PascalCase` for Python classes, and `camelCase` for JavaScript methods. Keep HTTP handling in routes and integration logic in services.

Start verification through `run.py`. Smoke-test `GET /health` and `GET /history`, then exercise the affected route and client. Point `HISTORY_FILE` at a temporary path during verification that writes sample results. For JavaScript changes, run `node --check frontend/app.js`.

## Contributions and Agent Workflow

Use short, imperative commit subjects. In pull requests, summarize the change, list checks performed, link relevant issues, and attach screenshots for visible changes.

Agents should state their plan before starting, ask when project sources leave a material decision unclear, and report the completed work and file locations.
