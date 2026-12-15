"""Tests for the Facade and its adapters (crb.main.facade)."""

from pathlib import Path

import pytest

from crb.main.facade import Facade
from crb.schema.issue import Issue

DATA = Path(__file__).parent / "data"
VALID = str(DATA / "valid.tsv")
VALID_B = str(DATA / "valid_b.tsv")  # same tokens as valid.tsv, one tag changed
ERRORS = str(DATA / "annotator_04_errors.tsv")
QUOTES = str(DATA / "quotes.tsv")  # 5 tokens, two of them are "quoted"

@pytest.fixture
def facade(tmp_path, monkeypatch):
    # The FS module writes to ./workspace: keep it inside a temporary folder.
    monkeypatch.chdir(tmp_path)
    return Facade()


def test_store_and_stored_path(facade):
    assert facade.can_open(VALID)
    resource_id = facade.store(VALID)
    assert Path(facade.stored_path(resource_id)).name == "valid.tsv"


def test_can_open_missing_file(facade):
    assert not facade.can_open("does_not_exist.tsv")


def test_stored_path_unknown_id(facade):
    with pytest.raises(FileNotFoundError):
        facade.stored_path("unknown1")


def test_validate_valid_file(facade):
    assert facade.validate(VALID) == (True, [])


def test_validate_file_with_errors(facade):
    valid, issues = facade.validate(ERRORS)
    assert valid is False
    assert issues and all(isinstance(issue, Issue) for issue in issues)


def test_compare_same_file(facade):
    matched, score = facade.compare(VALID, VALID)
    assert score == 100.0
    assert len(matched) == 6
    assert set(matched[0]) == {"sentence_id", "token_index", "label_a", "label_b"}


def test_compare_one_different_tag(facade):
    matched, score = facade.compare(VALID, VALID_B)
    assert score == 83.33
    different = [row for row in matched if row["label_a"] != row["label_b"]]
    assert different == [
        {"sentence_id": "s0002", "token_index": "1", "label_a": "PROPN", "label_b": "NOUN"}
    ]


def test_save_report_and_bundle(facade):
    resource_id = facade.store(VALID)
    report = facade.save_report({"valid": True}, resource_id)
    assert Path(report).name == "report.json"
    assert Path(facade.bundle(resource_id)).is_file()


class FakeSchema:
    """A Schema module that always finds one issue."""

    def validate(self, path):
        return False, [Issue(row=1, column="tag", type="fake", message="fake issue")]


def test_facade_uses_the_module_it_is_given(facade):
    facade = Facade(schema=FakeSchema())
    valid, issues = facade.validate(VALID)
    assert valid is False
    assert issues[0].type == "fake"


def test_compare_reads_quote_tokens_as_text(facade):
    # Bug #94: a " token started a quoted cell, so tokens 4 and 5 disappeared.
    matched, score = facade.compare(QUOTES, QUOTES)
    assert len(matched) == 5
    assert [row["token_index"] for row in matched] == ["1", "2", "3", "4", "5"]
    assert score == 100.0