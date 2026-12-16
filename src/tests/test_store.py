
import json
import stat
import hashlib
from pathlib import Path

import pytest

from crb.fs.store import can_open, store, get_path, checksum


# F1: can_open() tests

def test_can_open_valid_tsv(tmp_path):
    file = tmp_path / "valid.tsv"
    file.write_text(
        "sentence_id\ttoken_index\ttoken\tlabel\n1\t1\tHello\tNOUN\n"
    )

    assert can_open(str(file)) is True


def test_can_open_nonexistent_file(tmp_path):
    file = tmp_path / "missing.tsv"

    assert can_open(str(file)) is False


def test_can_open_wrong_extension(tmp_path):
    file = tmp_path / "data.csv"
    file.write_text("id,name\n1,Ali\n")

    assert can_open(str(file)) is False


def test_can_open_directory(tmp_path):
    folder = tmp_path / "folder.tsv"
    folder.mkdir()

    assert can_open(str(folder)) is False


# F2: store() tests

def test_store_creates_copy_and_metadata(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source = tmp_path / "annotator.tsv"
    source.write_text(
        "sentence_id\ttoken_index\ttoken\tlabel\n1\t1\tHello\tNOUN\n"
    )

    original_content = source.read_bytes()

    resource_id = store(str(source))

    assert len(resource_id) == 8

    stored_folder = Path("workspace") / resource_id
    stored_file = stored_folder / "annotator.tsv"
    metadata_file = stored_folder / "metadata.json"

    assert stored_file.exists()
    assert metadata_file.exists()

    metadata = json.loads(
        metadata_file.read_text(encoding="utf-8")
    )

    assert metadata["name"] == "annotator.tsv"
    assert metadata["size"] == source.stat().st_size
    assert "date" in metadata
    assert metadata["sha256"] == hashlib.sha256(
        original_content
    ).hexdigest()

    # Stored copy must be read-only.
    assert not (stored_file.stat().st_mode & stat.S_IWRITE)

    # Original file must remain unchanged.
    assert source.exists()
    assert source.read_bytes() == original_content


# F2: get_path() tests

def test_get_path_returns_stored_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source = tmp_path / "annotator.tsv"
    source.write_text(
        "sentence_id\ttoken_index\ttoken\tlabel\n1\t1\tHello\tNOUN\n"
    )

    resource_id = store(str(source))

    result = get_path(resource_id)

    assert result == str(
        Path("workspace") / resource_id / "annotator.tsv"
    )
    assert Path(result).exists()


def test_get_path_invalid_resource_id(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(FileNotFoundError):
        get_path("invalid1")


# F5: checksum() tests

def test_checksum_returns_correct_sha256(tmp_path):
    file = tmp_path / "sample.tsv"
    content = "Hello World"
    file.write_text(content, encoding="utf-8")

    expected_checksum = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    assert checksum(str(file)) == expected_checksum
