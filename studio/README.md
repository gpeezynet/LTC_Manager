# SliceFoundry Studio

A local-only web interface for managing SliceFoundry pitch packs.

## Features

- View all pitch packs with validation status
- Inspect individual packs with file listings
- Edit pack files (Markdown and YAML)
- Run the validator and see structured results
- Safe path handling (no path traversal)

## Requirements

- Python 3.8+
- The existing SliceFoundry tools (no changes needed)

## Setup

1. Create a virtual environment:

```bash
python -m venv venv
```

2. Activate the virtual environment:

**Windows:**
```powershell
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r studio/requirements.txt
```

4. Install test dependencies (optional):

```bash
pip install pytest httpx
```

## Running the Server

Start the development server:

```bash
python -m uvicorn studio.app:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 in your browser.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/packs` | List all packs with status |
| GET | `/api/packs/{codename}` | Get pack details |
| GET | `/api/packs/{codename}/file/{name}` | Get file content |
| PUT | `/api/packs/{codename}/file/{name}` | Update file content |
| POST | `/api/packs/{codename}/validate` | Run validator |

## UI Routes

| Route | Description |
|-------|-------------|
| `/` | Pack list with status summary |
| `/pack/{codename}` | Pack detail view |
| `/pack/{codename}/edit/{name}` | File editor |

## Running Tests

```bash
pytest tests/ -v
```

## Security

- **Local only**: Binds to 127.0.0.1 by default
- **Path traversal protection**: Only allows known filenames
- **No auth**: Designed for local development only
- **Safe file operations**: Uses pathlib with validation
