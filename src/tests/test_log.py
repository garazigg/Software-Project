
import json
from datetime import datetime
from pathlib import Path

import pytest

from crb.fs import log


def test_log_action_creates_log_file(tmp_path, monkeypatch):
    resource_folder = tmp_path / "resource_01"
    resource_folder.mkdir()

    stored_file = resource_folder / "data.tsv"
    stored_file.write_text("id\tlabel\n1\tA\n", encoding="utf-8")

    monkeypatch.setattr(log, "get_path", lambda resource_id: str(stored_file))

    result = log.log_action("resource_01", "submit", "input_file=data.tsv")

    log_path = resource_folder / "log.jsonl"

    assert Path(result) == log_path
    assert log_path.exists()

    entry = json.loads(log_path.read_text(encoding="utf-8"))

    assert entry["action"] == "submit"
    assert entry["detail"] == "input_file=data.tsv"
    assert datetime.fromisoformat(entry["timestamp"])


def test_log_action_appends_entries(tmp_path, monkeypatch):
    resource_folder = tmp_path / "resource_02"
    resource_folder.mkdir()

    stored_file = resource_folder / "data.tsv"
    stored_file.write_text("id\tlabel\n1\tA\n", encoding="utf-8")

    monkeypatch.setattr(log, "get_path", lambda resource_id: str(stored_file))

    log.log_action("resource_02", "submit", "input_file=data.tsv")
    log.log_action("resource_02", "check", "output_file=report.json")

    entries = [
        json.loads(line)
        for line in (resource_folder / "log.jsonl").read_text(
            encoding="utf-8"
        ).splitlines()
    ]

    assert len(entries) == 2
    assert entries[0]["action"] == "submit"
    assert entries[1]["action"] == "check"


def test_log_action_raises_value_error_for_missing_resource(monkeypatch):
    def missing_resource(resource_id):
        raise FileNotFoundError("Resource not found")

    monkeypatch.setattr(log, "get_path", missing_resource)

    with pytest.raises(ValueError, match="Unknown resource id"):
        log.log_action("unknown_id", "submit")
