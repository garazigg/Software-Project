"""Tests for the Web API (crb.api.app). Skipped if FastAPI is not installed."""

from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from crb.api.app import app  # noqa: E402

DATA = Path(__file__).parent / "data"


@pytest.fixture
def client(tmp_path, monkeypatch):
    # The FS module writes to ./workspace: keep it inside a temporary folder.
    monkeypatch.chdir(tmp_path)
    return TestClient(app)


def upload(name: str, field: str = "file"):
    return (field, (name, (DATA / name).read_bytes(), "text/tab-separated-values"))


def test_home_page_and_health(client):
    assert "<html" in client.get("/").text.lower()
    assert client.get("/health").json()["status"] == "healthy"
    assert client.get("/js/app.js").status_code == 200


def test_submit_validate_package_download(client):
    response = client.post("/api/resources/submit", files=[upload("valid.tsv")])
    assert response.status_code == 200
    resource_id = response.json()["resource_id"]
    assert response.json()["filename"] == "valid.tsv"

    result = client.post(f"/api/resources/{resource_id}/validate").json()
    assert result["valid"] is True
    assert result["total_issues"] == 0

    package = client.post(f"/api/resources/{resource_id}/package").json()
    assert package["filename"] == f"{resource_id}.zip"
    download = client.get(package["download_url"])
    assert download.status_code == 200
    assert download.headers["content-type"] == "application/zip"

    stats = client.get("/api/dashboard/stats").json()
    assert stats["total_resources"] == 1
    assert stats["validated_resources"] == 1
    assert stats["zip_packages"] == 1

    resources = client.get("/api/resources").json()["resources"]
    assert resources[0]["filename"] == "valid.tsv"


def test_validate_file_with_issues(client):
    resource_id = client.post(
        "/api/resources/submit", files=[upload("annotator_04_errors.tsv")]
    ).json()["resource_id"]
    result = client.post(f"/api/resources/{resource_id}/validate").json()
    assert result["valid"] is False
    assert result["total_issues"] > 0
    assert set(result["issues"][0]) == {"row", "column", "type", "message"}


def test_agreement(client):
    response = client.post(
        "/api/resources/agreement",
        files=[upload("valid.tsv", "file_a"), upload("valid_b.tsv", "file_b")],
    )
    assert response.status_code == 200
    result = response.json()
    assert result["agreement_percentage"] == 83.33
    assert result["file_a"] == "valid.tsv"
    reports = client.get(f"/api/resources/{result['resource_id']}/reports").json()
        # The format checks run first, so report.json is there too (#92).
    assert [report["name"] for report in reports["reports"]] == ["report.json", "agreement.json"]
    assert client.get("/api/dashboard/stats").json()["agreement_checks"] == 1
    assert client.get("/api/dashboard/activity").json()["total_activities"] >= 3


def test_upload_too_big_is_refused(client, monkeypatch):
    # R1 (#69): the web had no size limit for uploads.
    monkeypatch.setattr("crb.api.app.MAX_UPLOAD_MB", 0)
    response = client.post("/api/resources/submit", files=[upload("valid.tsv")])
    assert response.status_code == 413
    assert "larger than 0 MB" in response.json()["detail"]
    assert client.get("/api/dashboard/stats").json()["total_resources"] == 0


def test_errors(client):
    assert client.post("/api/resources/unknown1/validate").status_code == 404
    assert client.post("/api/resources/unknown1/package").status_code == 400
    bad = ("file", ("notes.txt", b"hello", "text/plain"))
    assert client.post("/api/resources/submit", files=[bad]).status_code == 400
    assert client.get("/api/resources/unknown1/reports/secret.txt").status_code == 400

def test_agreement_with_format_errors_is_refused(client):
    # Bug #92: the web gave an agreement for a file with format errors.
    response = client.post(
        "/api/resources/agreement",
        files=[upload("valid.tsv", "file_a"), upload("annotator_04_errors.tsv", "file_b")],
    )
    assert response.status_code == 400
    assert "annotator_04_errors.tsv has" in response.json()["detail"]
    assert client.get("/api/dashboard/stats").json()["agreement_checks"] == 0