"""
SliceFoundry Studio - FastAPI web application.

A local-only web interface for managing pitch packs.
"""

from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from .services import packs
from .services.runner import run_validator
from .services.parse_validator import parse_validator_output, get_pack_status
from .services.tools import run_score, run_render, run_export_notebooklm
from .services.exports import (
    safe_resolve_export,
    get_export_content_type,
    PathTraversalError as ExportPathTraversalError,
)


# Initialize FastAPI app
app = FastAPI(
    title="SliceFoundry Studio",
    description="Local web interface for managing pitch packs",
    version="0.2.0",
)

# Setup templates and static files
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


# Pydantic models for request/response
class FileContent(BaseModel):
    content: str


class CreatePackRequest(BaseModel):
    codename: str
    title: Optional[str] = None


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


@app.post("/api/packs")
async def api_create_pack(body: CreatePackRequest):
    """Create a new pack from the template."""
    try:
        pack_path = packs.create_pack(body.codename, body.title)
    except packs.InvalidCodenameError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except packs.PackExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "codename": body.codename,
        "path": str(pack_path),
        "success": True,
    }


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


@app.post("/api/packs/{codename}/score")
async def api_score_pack(codename: str):
    """Run the scoring tool on a pack and return results."""
    try:
        # Validate codename first
        packs.safe_resolve_pack(codename)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")

    try:
        result = run_score(codename)
    except Exception as e:
        # Return raw output even on failure
        return {
            "score": None,
            "raw": {
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1,
            },
        }

    return result.to_dict()


@app.post("/api/packs/{codename}/render")
async def api_render_pack(codename: str):
    """Run the render tool on a pack and return output paths."""
    try:
        # Validate codename first
        packs.safe_resolve_pack(codename)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")

    try:
        result = run_render(codename)
    except Exception as e:
        # Return raw output even on failure
        return {
            "outputs": [],
            "raw": {
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1,
            },
        }

    return result.to_dict()


@app.post("/api/packs/{codename}/export_notebooklm")
async def api_export_notebooklm(codename: str):
    """Run the NotebookLM export tool on a pack and return output paths."""
    try:
        # Validate codename first
        packs.safe_resolve_pack(codename)
    except packs.PathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid codename")
    except packs.PackNotFoundError:
        raise HTTPException(status_code=404, detail="Pack not found")

    try:
        result = run_export_notebooklm(codename)
    except Exception as e:
        # Return raw output even on failure
        return {
            "outputs": [],
            "raw": {
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1,
            },
        }

    return result.to_dict()


@app.get("/exports/{path:path}")
async def serve_export(path: str):
    """Serve files from the exports directory with path traversal protection."""
    try:
        file_path = safe_resolve_export(path)
    except ExportPathTraversalError:
        raise HTTPException(status_code=400, detail="Invalid path")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")

    # Read file content
    if file_path.is_dir():
        raise HTTPException(status_code=400, detail="Cannot serve directory")

    content = file_path.read_bytes()
    content_type = get_export_content_type(path)

    return Response(content=content, media_type=content_type)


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

        # Get score (cached or quick check)
        score = None
        try:
            score_result = run_score(pack["codename"])
            score = score_result.score
        except Exception:
            pass

        results.append({
            "codename": pack["codename"],
            "status": status,
            "error_count": error_count,
            "warning_count": warning_count,
            "score": score,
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

    # Get score
    score = None
    try:
        score_result = run_score(codename)
        score = score_result.score
    except Exception:
        pass

    return templates.TemplateResponse("pack.html", {
        "request": request,
        "codename": codename,
        "files": files,
        "status": status,
        "validation": validation,
        "score": score,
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


@app.post("/create-pack", response_class=HTMLResponse)
async def create_pack_form(request: Request):
    """Handle pack creation form submission."""
    form = await request.form()
    codename = form.get("codename", "").strip()
    title = form.get("title", "").strip() or None

    try:
        packs.create_pack(codename, title)
        return RedirectResponse(url=f"/pack/{codename}", status_code=303)
    except packs.InvalidCodenameError as e:
        # Redirect back to index with error
        return templates.TemplateResponse("index.html", {
            "request": request,
            "packs": [],  # Will be refetched on next load
            "error": str(e),
        })
    except packs.PackExistsError as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "packs": [],
            "error": str(e),
        })
