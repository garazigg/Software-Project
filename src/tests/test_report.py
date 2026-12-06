
import json
from pathlib import Path

import pytest

from crb.fs.report import write_report


def test_write_report_creates_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    data = {
        "valid": True,
        "issues": []
    }

    result = write_report(data, "test1234")

    assert result == str(resource_folder / "report.json")
    assert Path(result).exists()


def test_write_report_contains_correct_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    data = {
        "valid": False,
        "issues": ["Missing label"]
    }

    write_report(data, "test1234")

    with open(resource_folder / "report.json", encoding="utf-8") as file:
        report = json.load(file)

    assert report["valid"] is False
    assert report["issues"] == ["Missing label"]
    assert "created" in report


def test_write_report_custom_name(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    result = write_report(
        {"percentage": 80.0},
        "test1234",
        name="agreement"
    )

    assert result == str(resource_folder / "agreement.json")
    assert Path(result).exists()


def test_write_report_missing_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(FileNotFoundError):
        write_report({"valid": True}, "invalid1")


def test_write_report_preserves_unicode(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    write_report(
        {"message": "Validación correcta"},
        "test1234"
    )

    content = (resource_folder / "report.json").read_text(
        encoding="utf-8"
    )

    assert "Validación correcta" in content
    assert "\\u" not in content
