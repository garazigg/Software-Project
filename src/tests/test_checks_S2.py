"""Tests for check_columns (S2) in crb/schema/checks_S2.py.

Run with: python -m pytest -v   (only S2: python -m pytest tests/test_checks_S2.py -v)

Most tests build a small DataFrame with make_df() instead of reading a file:
S2 works on a DataFrame, so this tests S2 alone, and every input is visible in the test.
Two tests use files, to check that S1 (read_tsv) and S2 work together.
"""

from pathlib import Path

import pandas

from crb.schema.checks_S1 import read_tsv
from crb.schema.checks_S2 import EXPECTED_COLUMNS, check_columns

DATA = Path(__file__).parent / "data"  # folder with the test files


def make_df(**changes):
    """Build a correct DataFrame of 3 tokens, like read_tsv returns it.

        _line  sentence_id  token_index  form    tag    annotation_target  start  end
          2      s0001          1        Ane     PROPN         1              0     3
          3      s0001          2        waited  VERB          1              4    10
          6      s0002          1        Iker    PROPN         1             12    16

    _line jumps from 3 to 6, as after a blank line.
    Each named argument replaces a whole column, e.g. make_df(token_index=["1", "01", "1"]);
    a new name adds a column.
    """
    data = {
        "document_id": ["d01", "d01", "d01"],
        "sentence_id": ["s0001", "s0001", "s0002"],
        "token_index": ["1", "2", "1"],
        "token_id": ["t000001", "t000002", "t000003"],
        "form": ["Ane", "waited", "Iker"],
        "tag": ["PROPN", "VERB", "PROPN"],
        "annotation_target": ["1", "1", "1"],
        "start": ["0", "4", "12"],
        "end": ["3", "10", "16"],
        "_line": [2, 3, 6],
    }
    data.update(changes)
    return pandas.DataFrame(data)


# --- Column names ---

def test_correct_dataframe_has_no_issues():
    """A correct DataFrame: no problems."""
    assert check_columns(make_df()) == []


def test_helper_column_line_is_not_reported():
    """_line is added by read_tsv, so it is never an unexpected column."""
    issues = check_columns(make_df())
    assert all(issue.column != "_line" for issue in issues)


def test_missing_column():
    """A missing column: one column_name issue on the header line (row 1)."""
    df = make_df().drop(columns=["tag"])
    issues = check_columns(df)
    assert [(i.row, i.column, i.type) for i in issues] == [(1, "tag", "column_name")]
    assert issues[0].message == "Missing column 'tag'"


def test_unexpected_column():
    """An extra column: one column_name issue on the header line."""
    df = make_df(label=["x", "y", "z"])
    issues = check_columns(df)
    assert [(i.row, i.column, i.type) for i in issues] == [(1, "label", "column_name")]
    assert issues[0].message == "Unexpected column 'label'"


def test_renamed_column_gives_missing_and_unexpected():
    """label instead of tag: one missing + one unexpected column, in this order."""
    df = make_df().rename(columns={"tag": "label"})
    issues = check_columns(df)
    assert [(i.column, i.message) for i in issues] == [
        ("tag", "Missing column 'tag'"),
        ("label", "Unexpected column 'label'"),
    ]


def test_missing_column_is_not_format_checked():
    """No token_index column: only the column_name issue, no crash."""
    df = make_df().drop(columns=["token_index"])
    issues = check_columns(df)
    assert [i.type for i in issues] == ["column_name"]


# --- token_index ---

def test_token_index_bad_values():
    """'01', '1.0', '-1', ' 3', '0' are problems (", value" shows which value failed)."""
    for value in ["01", "1.0", "-1", " 3", "0"]:
        issues = check_columns(make_df(token_index=["1", value, "1"]))
        assert [(i.row, i.column, i.type) for i in issues] == [(3, "token_index", "column_format")], value


def test_token_index_good_values():
    """'1' and '12' (several digits) are correct; only the format is checked, not the order."""
    assert check_columns(make_df(token_index=["1", "12", "1"])) == []


def test_token_index_uses_real_line_number():
    """The row number comes from _line: line 6, not 4 (position 2 + 2)."""
    issues = check_columns(make_df(token_index=["1", "2", "01"]))
    assert issues[0].row == 6
    assert issues[0].message == "token_index '01' is not a positive whole number"


def test_several_bad_rows_in_one_column():
    """Two bad rows: two issues, in file order."""
    issues = check_columns(make_df(token_index=["01", "2", "x"]))
    assert [(i.row, i.column) for i in issues] == [(2, "token_index"), (6, "token_index")]


def test_empty_cells_are_skipped():
    """Empty cells and cells with only spaces are left to S3 check_missing."""
    df = make_df(token_index=["", "   ", "1"], annotation_target=["", "1", "1"],
                 start=["0", "", "12"], end=["3", "", "16"])
    assert check_columns(df) == []


# --- annotation_target ---

def test_annotation_target_bad_values():
    """Only '0' and '1' are allowed: '2', 'yes', ' 1', '1.0' are problems."""
    for value in ["2", "yes", " 1", "1.0"]:
        issues = check_columns(make_df(annotation_target=["1", value, "0"]))
        assert [(i.row, i.column) for i in issues] == [(3, "annotation_target")], value


# --- start and end: format ---

def test_start_end_bad_values():
    """'-1', '3.5', '07', ' 4' are problems in start and in end (format only, no order issue)."""
    for column in ["start", "end"]:
        for value in ["-1", "3.5", "07", " 4"]:
            values = ["0", value, "12"] if column == "start" else ["3", value, "16"]
            issues = check_columns(make_df(**{column: values}))
            assert [(i.row, i.column, i.type) for i in issues] == [(3, column, "column_format")], (column, value)


def test_start_zero_is_correct():
    """0 is a correct start (start counts from 0; token_index counts from 1)."""
    assert check_columns(make_df(start=["0", "4", "12"])) == []


# --- start and end: order ---

def test_end_equal_to_start():
    """end = start is a problem: a token has at least one character."""
    issues = check_columns(make_df(start=["0", "4", "12"], end=["3", "4", "16"]))
    assert [(i.row, i.column) for i in issues] == [(3, "end")]
    assert issues[0].message == "end (4) must be greater than start (4)"


def test_end_smaller_than_start():
    """end < start is a problem; compared as numbers (as text, "5" > "12")."""
    issues = check_columns(make_df(start=["0", "4", "12"], end=["3", "10", "5"]))
    assert [(i.row, i.column) for i in issues] == [(6, "end")]


def test_order_not_checked_when_format_is_wrong():
    """A wrong start format: only the format problem, no order problem."""
    issues = check_columns(make_df(start=["0", "abc", "12"]))
    assert [(i.column, i.type) for i in issues] == [("start", "column_format")]


# --- Several problems at once ---

def test_problems_in_several_columns_come_in_order():
    """All problems in one run: column names first, then formats, then start/end order."""
    df = make_df(token_index=["1", "01", "1"], end=["3", "10", "5"]).rename(columns={"tag": "label"})
    issues = check_columns(df)
    assert [(i.column, i.type) for i in issues] == [
        ("tag", "column_name"),
        ("label", "column_name"),
        ("token_index", "column_format"),
        ("end", "column_format"),
    ]


# --- Together with read_tsv (S1) ---

def test_valid_file_from_read_tsv():
    """valid.tsv read by read_tsv: no problems in S1 or S2; 9 columns + _line."""
    df, read_issues = read_tsv(DATA / "valid.tsv")
    assert read_issues == []
    assert check_columns(df) == []
    assert list(df.columns) == EXPECTED_COLUMNS + ["_line"]


def test_header_only_file(tmp_path):
    """A file with only the header (e.g. an empty template): no problems, no crash.

    tmp_path is a temporary folder that pytest creates and deletes.
    """
    path = tmp_path / "header_only.tsv"
    path.write_text("\t".join(EXPECTED_COLUMNS) + "\n", encoding="utf-8")
    df, read_issues = read_tsv(path)
    assert read_issues == []
    assert len(df) == 0
    assert check_columns(df) == []
