"""Tests for the Runner (crb.main.orchestrator.Orchestrator)."""

import json
import zipfile
from pathlib import Path

import pytest

from crb.main.orchestrator import CRBError, Orchestrator

DATA = Path(__file__).parent / "data"
VALID = str(DATA / "valid.tsv")
VALID_B = str(DATA / "valid_b.tsv")  # same tokens as valid.tsv, one tag changed
QUOTES = str(DATA / "quotes.tsv")  # valid, but other tokens than valid.tsv
ERRORS = str(DATA / "annotator_04_errors.tsv")


@pytest.fixture
def runner(tmp_path, monkeypatch):
    # The FS module writes to ./workspace: keep it inside a temporary folder.
    monkeypatch.chdir(tmp_path)
    return Orchestrator()


def test_submit_returns_id(runner):
    resource_id = runner.submit(VALID)
    assert len(resource_id) == 8
    assert Path("workspace", resource_id, "valid.tsv").is_file()


def test_submit_missing_file(runner):
    with pytest.raises(CRBError, match="Cannot open"):
        runner.submit("does_not_exist.tsv")


def test_check_valid_file(runner):
    result = runner.check(runner.submit(VALID))
    assert result.valid is True
    assert result.issues == []
    report = json.loads(Path(result.report_path).read_text(encoding="utf-8"))
    assert report["valid"] is True
    assert report["issues"] == []


def test_check_writes_report_also_with_issues(runner):
    result = runner.check(runner.submit(ERRORS))
    assert result.valid is False
    report = json.loads(Path(result.report_path).read_text(encoding="utf-8"))
    assert report["valid"] is False
    assert len(report["issues"]) == len(result.issues) > 0


def test_check_unknown_id(runner):
    with pytest.raises(CRBError, match="Unknown resource id"):
        runner.check("unknown1")


def test_agree_writes_agreement_report(runner):
    id_a, id_b = runner.submit(VALID), runner.submit(VALID_B)
    result = runner.agree(id_a, id_b)
    assert result.tokens == 6
    assert result.agreement == 83.33
    assert len(result.disagreements) == 1
    assert Path(result.report_path) == Path("workspace", id_a, "agreement.json")
    report = json.loads(Path(result.report_path).read_text(encoding="utf-8"))
    assert report["agreement"] == 83.33


def test_agree_different_tokens(runner):
    with pytest.raises(CRBError, match="Cannot compare"):
        runner.agree(runner.submit(VALID), runner.submit(QUOTES))


def test_package_before_check(runner):
    with pytest.raises(CRBError, match="crb check"):
        runner.package(runner.submit(VALID))


def test_package_after_check(runner):
    resource_id = runner.submit(VALID)
    runner.check(resource_id)
    zip_path = runner.package(resource_id)
    with zipfile.ZipFile(zip_path) as archive:
        assert {"valid.tsv", "metadata.json", "report.json"} <= set(archive.namelist())


def test_run_one_file(runner):
    result = runner.run(VALID)
    assert len(result.files) == 1
    assert result.files[0].check.valid is True
    assert Path(result.files[0].bundle_path).is_file()
    assert result.agreement is None


def test_run_two_files_puts_agreement_in_zip_of_a(runner):
    result = runner.run(VALID, VALID_B)
    assert len(result.files) == 2
    assert result.agreement is not None
    assert result.agreement.agreement == 83.33
    with zipfile.ZipFile(result.files[0].bundle_path) as archive:
        assert "agreement.json" in archive.namelist()


def test_run_two_files_with_issues_skips_agreement(runner):
    result = runner.run(VALID, ERRORS)
    assert result.agreement is None
    assert [file_run.check.valid for file_run in result.files] == [True, False]


def test_run_stores_nothing_if_a_file_cannot_be_opened(runner):
    with pytest.raises(CRBError):
        runner.run(VALID, "does_not_exist.tsv")
    assert not Path("workspace").exists()

def test_run_two_files_with_different_tokens_still_packages_both(runner):
    # Bug #93: no ZIP was made when the two valid files had different tokens.
    with pytest.raises(CRBError, match="Token mismatch.*still checked and packaged"):
        runner.run(VALID, QUOTES)
    zips = list(Path("workspace").glob("*.zip"))
    assert len(zips) == 2


def test_submit_logs_filename_and_sha256(runner):
    resource_id = runner.submit(VALID)

    log_path = Path("workspace", resource_id, "log.jsonl")
    entries = [json.loads(line) for line in log_path.read_text().splitlines()]

    assert len(entries) == 1
    assert entries[0]["action"] == "submit"
    assert "valid.tsv" in entries[0]["detail"]
    assert "sha256=" in entries[0]["detail"]


def test_check_logs_report(runner):
    resource_id = runner.submit(VALID)
    runner.check(resource_id)

    entries = [
        json.loads(line)
        for line in Path("workspace", resource_id, "log.jsonl").read_text().splitlines()
    ]

    check_entry = next(entry for entry in entries if entry["action"] == "check")
    assert "report.json" in check_entry["detail"]


def test_agree_logs_agreement_report(runner):
    id_a = runner.submit(VALID)
    id_b = runner.submit(VALID_B)

    runner.agree(id_a, id_b)

    entries = [
        json.loads(line)
        for line in Path("workspace", id_a, "log.jsonl").read_text().splitlines()
    ]

    agree_entry = next(entry for entry in entries if entry["action"] == "agree")
    assert "agreement.json" in agree_entry["detail"]
    assert id_b in agree_entry["detail"]

def test_package_logs_action_and_includes_log_in_zip(runner):
    resource_id = runner.submit(VALID)
    runner.check(resource_id)

    zip_path = runner.package(resource_id)

    log_path = Path("workspace", resource_id, "log.jsonl")
    entries = [json.loads(line) for line in log_path.read_text().splitlines()]

    assert entries[-1]["action"] == "package"

    with zipfile.ZipFile(zip_path) as archive:
        assert "log.jsonl" in archive.namelist()

        archived_entries = [
            json.loads(line)
            for line in archive.read("log.jsonl").decode("utf-8").splitlines()
        ]

    assert archived_entries[-1]["action"] == "package"
