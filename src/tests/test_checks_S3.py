"""Tests for S3 check_missing (crb/schema/checks_S3.py)."""

import pandas

from crb.schema.checks_S1 import read_tsv
from crb.schema.checks_S3 import check_missing
from crb.schema.issue import Issue

COLUMNS = ["document_id", "sentence_id", "token_index", "token_id", "form",
           "tag", "annotation_target", "start", "end"]


def make_df(rows: list[list[str]], lines: list[int]) -> pandas.DataFrame:
    """Build a DataFrame like the one read_tsv returns: 9 text columns + "_line"."""
    df = pandas.DataFrame(rows, columns=COLUMNS, dtype=str)
    df["_line"] = lines
    return df


ROW = ["d1", "s0001", "1", "t000001", "The", "DET", "1", "0", "3"]


def test_no_empty_cells():
    assert check_missing(make_df([ROW], [2])) == []


def test_empty_string():
    row = ROW.copy()
    row[5] = ""
    assert check_missing(make_df([row], [2])) == [
        Issue(2, "tag", "missing_value", "Empty cell")
    ]


def test_only_spaces_and_tab():
    row1, row2 = ROW.copy(), ROW.copy()
    row1[4] = "   "
    row2[5] = "\t"
    issues = check_missing(make_df([row1, row2], [2, 3]))
    assert [(i.row, i.column) for i in issues] == [(2, "form"), (3, "tag")]


def test_row_number_comes_from_line():
    # A blank line between sentences: the second row is on line 4, not 3.
    row = ROW.copy()
    row[2] = ""
    issues = check_missing(make_df([ROW, row], [2, 4]))
    assert issues == [Issue(4, "token_index", "missing_value", "Empty cell")]


def test_several_cells_in_file_order():
    row1, row2 = ROW.copy(), ROW.copy()
    row1[0], row1[8], row2[4] = "", "", ""
    issues = check_missing(make_df([row1, row2], [2, 3]))
    assert [(i.row, i.column) for i in issues] == [(2, "document_id"), (2, "end"), (3, "form")]


def test_line_column_is_not_reported():
    issues = check_missing(make_df([ROW], [2]))
    assert all(i.column != "_line" for i in issues)


def test_header_only():
    assert check_missing(make_df([], [])) == []


def test_with_read_tsv(tmp_path):
    # The real way S6 uses it: read_tsv first, then check_missing.
    path = tmp_path / "missing.tsv"
    path.write_text(
        "\t".join(COLUMNS) + "\n"
        + "\t".join(ROW) + "\n"
        + "\n"  # blank line between sentences (line 3)
        + "d1\ts0002\t1\tt000002\t\tNOUN\t1\t4\t7\n",  # empty form on line 4
        encoding="utf-8",
    )
    df, read_issues = read_tsv(str(path))
    assert read_issues == []
    assert check_missing(df) == [Issue(4, "form", "missing_value", "Empty cell")]
