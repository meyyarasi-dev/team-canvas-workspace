# Team Canvas Workspace

A browser-based shared drawing board for team brainstorming with optimistic version checking.

## Features
- Create boards and place labeled notes or rectangles
- Move/delete objects with version-based conflict detection
- Live updates via periodic synchronization
- SVG-based whiteboard with a distinct simple interface

## Version 2 features

SQLite revision persistence (CANVAS_DB), comments, revision listing, historical snapshots and version-checked restore. Shared links are bearer-style access; use only in trusted local environments.

## Architecture

- `app.py`: HTTP routing, input models, application lifecycle.
- `history.py`: domain logic and extended features.
- `test_app.py` and `test_extended.py`: regression and feature integration tests.
- `Dockerfile`: reproducible container setup.

## Version 3 features

Atomic multi-shape edits, duplicate boards with fresh shape IDs and SVG export with XML-escaped labels. Board snapshots remain persistent; collaboration uses version checks.

New modules: `batch_edit.py`, `rendering.py`. See [architecture and API workflow](ARCHITECTURE.md). Run `python example_client.py` against a running local application.

## Run locally

Requires Python 3.11+.

```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for the API reference. Open the root URL for the drawing board. Board state and revisions persist in SQLite.

## Tests

```bash
python -m unittest discover -v
```

## Scope

This application is intended for local development and demonstration. It is not production-ready. Dependencies have their own licenses.
