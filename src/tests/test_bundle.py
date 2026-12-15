
from pathlib import Path
import zipfile

import pytest

from crb.fs.bundle import bundle


def test_bundle_creates_zip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    (resource_folder / "annotator.tsv").write_text("id\ttoken\n1\tHello\n")
    (resource_folder / "metadata.json").write_text('{"name": "annotator.tsv"}')
    (resource_folder / "report.json").write_text('{"valid": true}')

    result = bundle("test1234")

    assert result == str(Path("workspace") / "test1234.zip")
    assert Path(result).exists()



def test_bundle_contains_all_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    files = [
        "annotator.tsv",
        "metadata.json",
        "report.json",
        "agreement.json",
        "log.jsonl",
    ]

    for filename in files:
        (resource_folder / filename).write_text("test data")

    result = bundle("test1234")

    with zipfile.ZipFile(result, "r") as zip_file:
        assert set(zip_file.namelist()) == set(files)    




def test_bundle_uses_deflate_compression(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    (resource_folder / "report.json").write_text('{"valid": true}')

    result = bundle("test1234")

    with zipfile.ZipFile(result, "r") as zip_file:
        for file_info in zip_file.infolist():
            assert file_info.compress_type == zipfile.ZIP_DEFLATED



def test_bundle_missing_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(ValueError):
        bundle("invalid1")

    assert not (Path("workspace") / "invalid1.zip").exists()


def test_bundle_missing_report(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    resource_folder = Path("workspace") / "test1234"
    resource_folder.mkdir(parents=True)

    (resource_folder / "metadata.json").write_text("{}")

    with pytest.raises(ValueError):
        bundle("test1234")

    assert not (Path("workspace") / "test1234.zip").exists()
