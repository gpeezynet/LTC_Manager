"""
SliceFoundry Studio - FastAPI web application.

A local-only web interface for managing pitch packs.
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from .services import packs
from .services.runner import run_validator
from .services.parse_validator import parse_validator_output, get_pack_status


# Initialize FastAPI app
app = FastAPI(
    title="SliceFoundry Studio",
    description="Local web interface for managing pitch packs",
    version="0.1.0",
)

# Setup templates and static files
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


# Pydantic models for request/response
class FileContent(BaseModel):
    content: str


# --- API Routes ---

@app.get("/api/packs")
async def api_list_packs():
    """List all pitch packs with their validation status."""
    pack_list = packs.list_packs()
    results = []

    for pack in pack_list:
        try:
            run_result = run_validator(pack["codename"])
            parsed = parse_validator_output(run_result)
            status = get_pack_status(parsed)
        except Exception:
            status = "errors"

        results.append({
            "codename": pack["codename"],
            "status": status,
        })

    return {"packs": results}


@app.get("/api/packs/{codename}")
async def api_get_pack(codename: str):
    """Get details for a specific pack including file list and validation status."""
    try:
        files = packs.list_pack_files(codename)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")

    try:
        run_result = run_validator(codename)
        parsed = parse_validator_output(run_result)
        status = get_pack_status(parsed)
        validation = parsed.to_dict()
    except Exception as e:
        status = "errors"
        validation = {"errors": [{"type": "validation_failed", "message": str(e)}], "warnings": {}, "raw": {}}

    return {
        "codename": codename,
        "files": files,
        "status": status,
        "validation": validation,
    }


@app.get("/api/packs/{codename}/file/{name}")
async def api_get_file(codename: str, name: str):
    """Get the content of a specific file in a pack."""
    try:
        content = packs.read_file(codename, name)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.InvalidFilenameError:
        raise HTTPException(status_code=400, detail="Invalid filename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")

    if content is None:
        raise HTTPException(status_code=404, detail="File not found")

    return {
        "codename": codename,
        "filename": name,
        "content": content,
    }


@app.put("/api/packs/{codename}/file/{name}")
async def api_put_file(codename: str, name: str, body: FileContent):
    """Update the content of a specific file in a pack."""
    try:
        packs.write_file(codename, name, body.content)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.InvalidFilenameError:
        raise HTTPException(status_code=400, detail="Invalid filename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to write file: {e}")

    return {
        "codename": codename,
        "filename": name,
        "success": True,
    }


@app.post("/api/packs/{codename}/validate")
async def api_validate_pack(codename: str):
    """Run the validator on a pack and return structured results."""
    try:
        run_result = run_validator(codename)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {e}")

    parsed = parse_validator_output(run_result)
    return parsed.to_dict()


# --- HTML Routes ---

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Show the pack list page."""
    pack_list = packs.list_packs()
    results = []

    for pack in pack_list:
        try:
            run_result = run_validator(pack["codename"])
            parsed = parse_validator_output(run_result)
            status = get_pack_status(parsed)
            error_count = len(parsed.errors)
            warning_count = sum(len(v) for v in parsed.warnings.values())
        except Exception:
            status = "errors"
            error_count = 1
            warning_count = 0

        results.append({
            "codename": pack["codename"],
            "status": status,
            "error_count": error_count,
            "warning_count": warning_count,
        })

    return templates.TemplateResponse("index.html", {
        "request": request,
        "packs": results,
    })


@app.get("/pack/{codename}", response_class=HTMLResponse)
async def pack_detail(request: Request, codename: str):
    """Show the pack detail page."""
    try:
        files = packs.list_pack_files(codename)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")

    try:
        run_result = run_validator(codename)
        parsed = parse_validator_output(run_result)
        status = get_pack_status(parsed)
        validation = parsed.to_dict()
    except Exception as e:
        status = "errors"
        validation = {"errors": [{"type": "validation_failed", "message": str(e)}], "warnings": {}, "raw": {}}

    return templates.TemplateResponse("pack.html", {
        "request": request,
        "codename": codename,
        "files": files,
        "status": status,
        "validation": validation,
    })


@app.get("/pack/{codename}/edit/{name}", response_class=HTMLResponse)
async def edit_file(request: Request, codename: str, name: str):
    """Show the file editor page."""
    try:
        content = packs.read_file(codename, name)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.InvalidFilenameError:
        raise HTTPException(status_code=400, detail="Invalid filename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")

    if content is None:
        content = ""  # Allow editing non-existent optional files

    return templates.TemplateResponse("edit.html", {
        "request": request,
        "codename": codename,
        "filename": name,
        "content": content,
    })
