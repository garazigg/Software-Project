"""Web API and web page of CRB (the red "Web" box of the architecture drawing).

The Web is one more user interface, like ``cli.py``: it only talks to the Runner
(``Orchestrator``) through the ``RunnerInterface``, and never calls the modules
(fs, schema, agreement) itself. The dashboard, the lists and the downloads only *read*
the files that the FS module writes in ``./workspace``.

Run it from the repository root:

    uvicorn crb.api.app:app --reload        # then open http://127.0.0.1:8000

The web page itself (HTML, CSS, JS, images) is in ``frontend/``, next to this file.
"""

from __future__ import annotations

import json
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from crb.main.interfaces import RunnerInterface
from crb.main.orchestrator import CRBError, Orchestrator

FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"
REPORT_NAMES = ("report.json", "agreement.json")
MAX_UPLOAD_MB = 10  # bigger files are refused by the web (#69); the command line has no limit

app = FastAPI(
    title="CRB - CLARIAH Resource Builder",
    description="Web application for the CRB software.",
    version="1.0.0",
)

runner: RunnerInterface = Orchestrator()


def workspace() -> Path:
    """The folder where the FS module writes: ``./workspace`` in the current folder."""
    return Path("workspace")


async def save_upload(upload: UploadFile, folder: Path) -> Path:
    """Save an uploaded TSV file in ``folder`` with its own name and return its path."""
    name = Path(upload.filename or "").name
    if Path(name).suffix.lower() != ".tsv":
        raise HTTPException(status_code=400, detail="Please upload a TSV file.")
    content = await upload.read()
    await upload.close()
    if not content:
        raise HTTPException(status_code=400, detail=f"{name} is empty.")
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail=f"{name} is larger than {MAX_UPLOAD_MB} MB. Use the command line (crb run) "
            "for big files.",
        )
    path = folder / name
    path.write_bytes(content)
    return path


def read_json(path: Path) -> dict | None:
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return None


def stored_resources() -> list[tuple[Path, dict]]:
    """Every resource folder in the workspace with its metadata."""
    if not workspace().is_dir():
        return []
    resources = []
    for folder in workspace().iterdir():
        metadata = read_json(folder / "metadata.json") if folder.is_dir() else None
        if metadata is not None:
            resources.append((folder, metadata))
    return resources


# --- Web page ----------------------------------------------------------------------------

app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")
app.mount("/images", StaticFiles(directory=FRONTEND_DIR / "images"), name="images")


@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health_check():
    return {"status": "healthy", "application": "CRB"}


# --- Dashboard ---------------------------------------------------------------------------


@app.get("/api/dashboard/stats")
def dashboard_stats():
    resources = stored_resources()
    zip_packages = len(list(workspace().glob("*.zip"))) if workspace().is_dir() else 0
    return {
        "success": True,
        "total_resources": len(resources),
        "validated_resources": sum((f / "report.json").is_file() for f, _ in resources),
        "agreement_checks": sum((f / "agreement.json").is_file() for f, _ in resources),
        "zip_packages": zip_packages,
    }


@app.get("/api/dashboard/activity")
def dashboard_activity():
    activities = []

    def add(kind: str, title: str, description: str, resource_id: str, path: Path, date=None):
        try:
            timestamp = datetime.fromisoformat(str(date)).timestamp()
        except (TypeError, ValueError):
            timestamp = path.stat().st_mtime
        activities.append({
            "type": kind,
            "title": title,
            "description": description,
            "resource_id": resource_id,
            "timestamp": datetime.fromtimestamp(timestamp).isoformat(timespec="seconds"),
            "_sort": timestamp,
        })

    for folder, metadata in stored_resources():
        resource_id, filename = folder.name, metadata.get("name", "Unknown")
        add("submission", "Resource Submitted", f"{filename} was added to the workspace.",
            resource_id, folder / "metadata.json", metadata.get("date"))

        report = read_json(folder / "report.json")
        if report is not None:
            title = "Schema Validation Passed" if report.get("valid") else "Schema Validation Completed"
            add("validation", title, f"Validation completed for {filename}.",
                resource_id, folder / "report.json", report.get("created"))

        agreement = read_json(folder / "agreement.json")
        if agreement is not None:
            add("agreement", "Agreement Analysis Completed",
                f"{agreement.get('resource_a')} and {agreement.get('resource_b')} were compared. "
                f"Agreement: {agreement.get('agreement')}%.",
                resource_id, folder / "agreement.json", agreement.get("created"))

    if workspace().is_dir():
        for zip_path in workspace().glob("*.zip"):
            add("package", "ZIP Package Created", f"Package {zip_path.name} was generated.",
                zip_path.stem, zip_path)

    activities.sort(key=lambda activity: activity["_sort"], reverse=True)
    recent = activities[:10]
    for activity in recent:
        activity.pop("_sort")
    return {"success": True, "total_activities": len(recent), "activities": recent}


# --- The steps, through the Runner -------------------------------------------------------


@app.post("/api/resources/submit")
async def submit_resource(file: UploadFile = File(...)):
    folder = Path(tempfile.mkdtemp(prefix="crb-upload-"))
    try:
        path = await save_upload(file, folder)
        resource_id = runner.submit(str(path))
    except CRBError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    return {
        "success": True,
        "message": "Resource submitted successfully.",
        "resource_id": resource_id,
        "filename": path.name,
    }


@app.post("/api/resources/{resource_id}/validate")
def validate_resource(resource_id: str):
    try:
        result = runner.check(resource_id)
    except CRBError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {
        "success": True,
        "resource_id": resource_id,
        "valid": result.valid,
        "total_issues": len(result.issues),
        "issues": [issue.to_dict() for issue in result.issues],
        "message": "Validation successful." if result.valid else "Validation completed with issues.",
    }


@app.post("/api/resources/agreement")
async def agreement_analysis(file_a: UploadFile = File(...), file_b: UploadFile = File(...)):
    folder = Path(tempfile.mkdtemp(prefix="crb-upload-"))
    try:
        # Two sub-folders, so two files with the same name do not overwrite each other.
        (folder / "a").mkdir()
        (folder / "b").mkdir()
        path_a = await save_upload(file_a, folder / "a")
        path_b = await save_upload(file_b, folder / "b")
        # Submit the files to the runner.
        ids = [runner.submit(str(path_a)), runner.submit(str(path_b))]
        # Like 'crb run': the format checks first, and no agreement on invalid files (#92).
        for path, resource_id in zip((path_a, path_b), ids):
            check = runner.check(resource_id)
            if not check.valid:
                raise HTTPException(
                    status_code=400,
                    detail=f"Agreement not computed: {path.name} has {len(check.issues)} "
                    f"format issue(s). Check it in Schema Validation (resource {resource_id}).",
                )
        result = runner.agree(ids[0], ids[1])
    except CRBError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    return {
        "success": True,
        "resource_id": result.resource_a,
        "file_a": path_a.name,
        "file_b": path_b.name,
        "agreement_percentage": result.agreement,
        "tokens": result.tokens,
        "disagreements": result.disagreements,
        "message": "Agreement analysis completed successfully.",
    }


@app.post("/api/resources/{resource_id}/package")
def create_package(resource_id: str):
    try:
        package_path = Path(runner.package(resource_id))
    except CRBError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return {
        "success": True,
        "resource_id": resource_id,
        "filename": package_path.name,
        "message": "ZIP package created successfully.",
        "download_url": f"/api/resources/{resource_id}/package/download",
    }


# --- Lists and downloads (read the workspace) --------------------------------------------


@app.get("/api/resources")
def list_resources():
    resources = [
        {
            "resource_id": folder.name,
            "filename": metadata.get("name", "Unknown"),
            "size": metadata.get("size", 0),
            "date": metadata.get("date", "Unknown"),
            "has_validation_report": (folder / "report.json").is_file(),
            "has_agreement_report": (folder / "agreement.json").is_file(),
        }
        for folder, metadata in stored_resources()
    ]
    resources.sort(key=lambda resource: str(resource["date"]), reverse=True)
    return {"success": True, "total_resources": len(resources), "resources": resources}


@app.get("/api/resources/{resource_id}/reports")
def list_reports(resource_id: str):
    folder = workspace() / resource_id
    if not folder.is_dir():
        raise HTTPException(status_code=404, detail=f"Resource '{resource_id}' not found.")
    reports = [
        {"name": name, "download_url": f"/api/resources/{resource_id}/reports/{name}"}
        for name in REPORT_NAMES
        if (folder / name).is_file()
    ]
    return {"success": True, "resource_id": resource_id, "total_reports": len(reports), "reports": reports}


@app.get("/api/resources/{resource_id}/reports/{report_name}")
def download_report(resource_id: str, report_name: str):
    if report_name not in REPORT_NAMES:
        raise HTTPException(status_code=400, detail="Invalid report name.")
    report_path = workspace() / Path(resource_id).name / report_name
    if not report_path.is_file():
        raise HTTPException(status_code=404, detail="Requested report does not exist.")
    return FileResponse(path=report_path, filename=report_name, media_type="application/json")


@app.get("/api/resources/{resource_id}/package/download")
def download_package(resource_id: str):
    package_path = workspace() / f"{Path(resource_id).name}.zip"
    if not package_path.is_file():
        raise HTTPException(status_code=404, detail="ZIP package not found. Create the package first.")
    return FileResponse(path=package_path, filename=package_path.name, media_type="application/zip")