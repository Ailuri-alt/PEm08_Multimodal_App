# Repository Guidelines

## Project Structure

- `backend/main.py` defines FastAPI routes and serves the web UI. `backend/models/schemas.py` defines request and response contracts. `backend/services/` handles model calls, Selenium page parsing, and JSON history.
- `frontend/` contains the HTML, CSS, and vanilla JavaScript served by FastAPI. `desktop/` contains a PyQt6 client and its HTTP adapter, `api_client.py`. Both clients use the same API.
- For API changes, use the routes and schemas as the source of truth and update `docs.md` and affected clients. For configuration, read `backend/config.py` and keep `env.example.txt` aligned with it.

## Local Development and Builds

Run these commands from the project root with a Python virtual environment active.

- `python -m pip install -r requirements.txt` installs backend dependencies.
- `python run.py` starts the backend with reload. By default, the web UI is at `http://localhost:8000` and Swagger is at `/docs`.
- `python -m pip install -r desktop/requirements.txt` installs desktop dependencies. With the backend running, use `python desktop/main.py` in a separate terminal.
- `python desktop/build.py` packages the Windows client into `desktop/dist/CompetitorMonitor.exe`. The executable connects to a separately running backend.

For live analysis, copy `env.example.txt` to a local `.env` and set `PROXY_API_KEY`. Keep credentials and local `history.json` contents out of commits. URL parsing uses Chrome and ChromeDriver.

## Coding Style and Verification

Use four-space indentation in Python and JavaScript. Follow `snake_case` for Python modules and functions, `PascalCase` for Python classes, and `camelCase` for JavaScript methods. Keep HTTP handling in routes and integration logic in services.

This snapshot has no automated suite or coverage target. Smoke-test `GET /health` and `GET /history` in Swagger, then exercise the affected flow in the web and desktop clients as applicable. Use sample inputs for live checks. For JavaScript changes, `node --check frontend/app.js` checks syntax.

## Contributions and Agent Workflow

This snapshot has no Git history. Use short, imperative commit subjects. In pull requests, summarize the change, list checks performed, link relevant issues, and attach screenshots for visible changes.

Agents should state their plan before starting, ask when project sources leave a material decision unclear, and report the completed work and file locations.
