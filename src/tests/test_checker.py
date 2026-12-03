"""Tests for SchemaChecker (S6) in crb/schema/checker.py.

Run with: python -m pytest -v   (only S6: python -m pytest tests/test_checker.py -v)

The five check functions are replaced by small fake functions (monkeypatch), so these tests
check only how S6 combines them, not the checks themselves (those have their own tests).
The path given to check() is never opened: the fake read_tsv does not read anything.

Why monkeypatch "checker.read_tsv" and not "checks_S1.read_tsv": checker.py does
"from crb.schema.checks_S1 import read_tsv", so it has its own name read_tsv;
that is the name check() calls, so that is the one to replace.

One test at the end uses the real functions on valid.tsv.
"""

from pathlib import Path

import pandas

from crb.schema import checker
from crb.schema.checker import SchemaChecker
from crb.schema.checks_S2 import EXPECTED_COLUMNS
from crb.schema.issue import Issue

DATA = Path(__file__).parent / "data"  # folder with the test files

# Example issues the fake checks return.
READ_ISSUE = Issue(3, "", "structure", "expected 9 fields, found 10")
COLUMN_ISSUE = Issue(1, "tag", "column_name", "Missing column 'tag'")
EXTRA_COLUMN_ISSUE = Issue(1, "label", "column_name", "Unexpected column 'label'")
MISSING_ISSUE = Issue(4, "form", "missing_value", "Empty cell")
DUPLICATE_ISSUE = Issue(6, "", "duplicate_row", "row repeats line 5")
LABEL_ISSUE = Issue(7, "tag", "unknown_label", "Unknown label 'FOO'")


def make_df(columns):
    """An empty DataFrame with these columns + _line: enough for S6, which only looks at the names."""
    return pandas.DataFrame(columns=list(columns) + ["_line"])


def fake_checks(monkeypatch, df, read=(), columns=(), missing=(), duplicates=(), labels=()):
    """Replace the five functions in checker.py with fakes.

    Each fake returns the given issues and writes its name in `called`,
    so a test can see which checks were run, and in which order.
    """
    called = []

    def fake_read_tsv(path):
        called.append("read_tsv")
        return df, list(read)

    def make_fake(name, issues):
        def fake(df):
            called.append(name)
            return list(issues)
        return fake

    monkeypatch.setattr(checker, "read_tsv", fake_read_tsv)
    monkeypatch.setattr(checker, "check_columns", make_fake("check_columns", columns))
    monkeypatch.setattr(checker, "check_missing", make_fake("check_missing", missing))
    monkeypatch.setattr(checker, "check_duplicates", make_fake("check_duplicates", duplicates))
    monkeypatch.setattr(checker, "check_labels", make_fake("check_labels", labels))
    return called


def test_file_that_cannot_be_read(monkeypatch):
    """read_tsv gives no DataFrame: False, only its issue, no other check is run."""
    called = fake_checks(monkeypatch, df=None, read=[READ_ISSUE])
    sc = SchemaChecker()
    assert sc.check("broken.tsv") is False
    assert sc.get_issues() == [READ_ISSUE]
    assert called == ["read_tsv"]


def test_missing_column_stops_after_check_columns(monkeypatch):
    """An expected column is missing: False, S3, S4, S5 are not called."""
    df = make_df([c for c in EXPECTED_COLUMNS if c != "tag"])
    called = fake_checks(monkeypatch, df, columns=[COLUMN_ISSUE])
    sc = SchemaChecker()
    assert sc.check("no_tag.tsv") is False
    assert sc.get_issues() == [COLUMN_ISSUE]
    assert called == ["read_tsv", "check_columns"]


def test_unexpected_column_does_not_stop(monkeypatch):
    """Only an unexpected column: all checks are still run."""
    df = make_df(EXPECTED_COLUMNS + ["label"])
    called = fake_checks(monkeypatch, df, columns=[EXTRA_COLUMN_ISSUE])
    sc = SchemaChecker()
    assert sc.check("extra_column.tsv") is False
    assert sc.get_issues() == [EXTRA_COLUMN_ISSUE]
    assert called == ["read_tsv", "check_columns", "check_missing",
                      "check_duplicates", "check_labels"]


def test_clean_file(monkeypatch):
    """No check finds a problem: True, empty list, all five functions run in order."""
    called = fake_checks(monkeypatch, make_df(EXPECTED_COLUMNS))
    sc = SchemaChecker()
    assert sc.check("clean.tsv") is True
    assert sc.get_issues() == []
    assert called == ["read_tsv", "check_columns", "check_missing",
                      "check_duplicates", "check_labels"]


def test_issues_from_several_checks(monkeypatch):
    """Issues from S3, S4 and S5 together: False, all of them, in check order."""
    fake_checks(monkeypatch, make_df(EXPECTED_COLUMNS),
                missing=[MISSING_ISSUE], duplicates=[DUPLICATE_ISSUE], labels=[LABEL_ISSUE])
    sc = SchemaChecker()
    assert sc.check("errors.tsv") is False
    assert sc.get_issues() == [MISSING_ISSUE, DUPLICATE_ISSUE, LABEL_ISSUE]


def test_second_check_starts_with_an_empty_list(monkeypatch):
    """One checker, two files: the issues of the first file are not kept."""
    fake_checks(monkeypatch, make_df(EXPECTED_COLUMNS), labels=[LABEL_ISSUE])
    sc = SchemaChecker()
    sc.check("first.tsv")
    fake_checks(monkeypatch, make_df(EXPECTED_COLUMNS))
    assert sc.check("second.tsv") is True
    assert sc.get_issues() == []


def test_get_issues_returns_a_copy(monkeypatch):
    """Changing the returned list does not change the checker's own list."""
    fake_checks(monkeypatch, make_df(EXPECTED_COLUMNS), labels=[LABEL_ISSUE])
    sc = SchemaChecker()
    sc.check("errors.tsv")
    sc.get_issues().clear()
    assert sc.get_issues() == [LABEL_ISSUE]


def test_new_checker_has_no_issues():
    """Before check() is called, the list is empty."""
    assert SchemaChecker().get_issues() == []


# --- With the real functions ---

def test_valid_file_with_real_checks():
    """valid.tsv with the real S1-S5: no problems."""
    sc = SchemaChecker()
    assert sc.check(DATA / "valid.tsv") is True
    assert sc.get_issues() == []
