"""Tests for check_duplicates (S4) in crb/schema/checks_S4.py.

Run with: python -m pytest -v   (only S4: python -m pytest tests/test_checks_S4.py -v)

Most tests build a small DataFrame with make_df() instead of reading a file:
S4 works on a DataFrame, so this tests S4 alone, and every input is visible in the test.
One test uses valid.tsv, to check that S1 (read_tsv) and S4 work together.
"""

from pathlib import Path

import pandas

from crb.schema.checks_S1 import read_tsv
from crb.schema.checks_S4 import check_duplicates

DATA = Path(__file__).parent / "data"  # folder with the test files


def make_df(rows, lines=None):
    """Build a DataFrame like read_tsv returns it, with only the columns S4 uses
    (the whole-row tests add a form column).

    rows  = list of (sentence_id, token_index, token_id), all as text;
    lines = the _line values; by default 2, 3, 4 ... (no blank lines).

    make_df([("s0001", "1", "t1"), ("s0001", "2", "t2")])  ->
        sentence_id  token_index  token_id  _line
          s0001          1          t1        2
          s0001          2          t2        3
    """
    df = pandas.DataFrame(rows, columns=["sentence_id", "token_index", "token_id"])
    df["_line"] = lines if lines is not None else list(range(2, len(rows) + 2))
    return df


# --- Correct data ---

def test_correct_dataframe_has_no_issues():
    """Two correct sentences; the same token_index in different sentences is fine."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "2", "t2"), ("s0001", "3", "t3"),
                  ("s0002", "1", "t4"), ("s0002", "2", "t5")],
                 lines=[2, 3, 4, 6, 7])
    assert check_duplicates(df) == []


def test_numbers_are_compared_as_numbers():
    """1 ... 12 is correct (as text "10" would come before "9")."""
    df = make_df([("s0001", str(n), f"t{n}") for n in range(1, 13)])
    assert check_duplicates(df) == []


# --- Repeated whole row ---

def test_repeated_whole_row():
    """Line 4 is a copy of line 3: one duplicate_row issue, nothing else."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "2", "t2"), ("s0001", "2", "t2")])
    issues = check_duplicates(df)
    assert [(i.row, i.column, i.type) for i in issues] == [(4, "", "duplicate_row")]
    assert issues[0].message == "row repeats line 3"


def test_row_that_differs_in_one_column_is_not_a_whole_copy():
    """Same token_index and token_id, but another form: two token issues, no duplicate_row."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "1", "t1")])
    df["form"] = ["Ane", "Iker"]
    issues = check_duplicates(df)
    assert [(i.row, i.column, i.type) for i in issues] == [
        (3, "token_index", "duplicate_token"),
        (3, "token_id", "duplicate_token"),
    ]


def test_copy_with_an_empty_cell_is_still_a_copy():
    """Both rows have an empty form: still a whole-row copy."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "1", "t1")])
    df["form"] = ["", ""]
    issues = check_duplicates(df)
    assert [i.type for i in issues] == ["duplicate_row"]


def test_completely_empty_rows_are_not_copies():
    """Rows with only empty cells (e.g. blank lines saved as tabs) are left to S3."""
    df = make_df([("s0001", "1", "t1"), ("", "", ""), ("", "", "")])
    assert check_duplicates(df) == []


# --- Repeated token_index ---

def test_repeated_token_index():
    """token_index 2 twice in s0001: one issue on the second row, with the first line."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "2", "t2"), ("s0001", "2", "t3")])
    issues = check_duplicates(df)
    assert [(i.row, i.column, i.type) for i in issues] == [(4, "token_index", "duplicate_token")]
    assert issues[0].message == "token_index 2 repeated in sentence s0001 (first on line 3)"


def test_token_index_three_times():
    """Three times the same token_index: two issues, both pointing to the first line."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "1", "t2"), ("s0001", "1", "t3")])
    issues = check_duplicates(df)
    assert [i.row for i in issues] == [3, 4]
    assert all("(first on line 2)" in i.message for i in issues)


def test_repeat_uses_real_line_numbers():
    """After a blank line: the issue is on line 6 (from _line), not on line 4."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "2", "t2"), ("s0001", "2", "t3")],
                 lines=[2, 3, 6])  # token_id differs, so not a whole-row copy
    issues = check_duplicates(df)
    assert issues[0].row == 6


# --- Repeated token_id ---

def test_repeated_token_id():
    """The same token_id in two sentences: one issue on the second row."""
    df = make_df([("s0001", "1", "t1"), ("s0002", "1", "t1")])
    issues = check_duplicates(df)
    assert [(i.row, i.column, i.type) for i in issues] == [(3, "token_id", "duplicate_token")]
    assert issues[0].message == "token_id t1 repeated (first on line 2)"


# --- Empty cells ---

def test_empty_cells_are_skipped():
    """Empty cells and cells with only spaces are left to S3: no repeats, no order issues."""
    df = make_df([("s0001", "1", ""), ("s0001", "2", ""),       # two empty token_id
                  ("s0001", "", "t3"), ("s0001", "", "t4"),     # two empty token_index
                  ("", "1", "t5"), ("  ", "1", "t6")])          # empty sentence_id
    assert check_duplicates(df) == []


# --- Order of token_index ---

def test_gap_in_token_index():
    """1, 2, 4, 5: one issue on 4 (5 follows 4 correctly)."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "2", "t2"),
                  ("s0001", "4", "t3"), ("s0001", "5", "t4")])
    issues = check_duplicates(df)
    assert [(i.row, i.column, i.type) for i in issues] == [(4, "token_index", "token_order")]
    assert issues[0].message == "token_index 4 follows 2 in sentence s0001, expected 3"


def test_sentence_does_not_start_with_1():
    """2, 3: the sentence must start with 1."""
    df = make_df([("s0001", "2", "t1"), ("s0001", "3", "t2")])
    issues = check_duplicates(df)
    assert [(i.row, i.type) for i in issues] == [(2, "token_order")]
    assert issues[0].message == "sentence s0001 starts with token_index 2, expected 1"


def test_wrong_order():
    """1, 3, 2: two issues (3 after 1, and 2 after 3)."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "3", "t2"), ("s0001", "2", "t3")])
    issues = check_duplicates(df)
    assert [(i.row, i.type) for i in issues] == [(3, "token_order"), (4, "token_order")]


def test_repeat_is_not_reported_again_as_order():
    """1, 2, 2, 3: only the repeat; the order is checked without the repeated row."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "2", "t2"),
                  ("s0001", "2", "t3"), ("s0001", "3", "t4")])
    issues = check_duplicates(df)
    assert [(i.row, i.type) for i in issues] == [(4, "duplicate_token")]


def test_sentence_with_wrong_format_is_not_order_checked():
    """s0001 has "01" (a format problem for S2): its order is not checked.
    s0002 is still checked."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "01", "t2"), ("s0001", "5", "t3"),
                  ("s0002", "1", "t4"), ("s0002", "3", "t5")])
    issues = check_duplicates(df)
    assert [(i.row, i.message) for i in issues] == [
        (6, "token_index 3 follows 1 in sentence s0002, expected 2"),
    ]


# --- Several problems at once ---

def test_problems_come_in_order():
    """All problems in one run: whole row, repeated token_index, repeated token_id, order."""
    df = make_df([("s0001", "1", "t1"), ("s0001", "1", "t2"),   # repeated token_index (line 3)
                  ("s0002", "2", "t1"),                         # repeated token_id + starts with 2 (line 4)
                  ("s0001", "1", "t1")])                        # copy of line 2 (line 5)
    issues = check_duplicates(df)
    assert [(i.row, i.column, i.type) for i in issues] == [
        (5, "", "duplicate_row"),
        (3, "token_index", "duplicate_token"),
        (4, "token_id", "duplicate_token"),
        (4, "token_index", "token_order"),
    ]


# --- Together with read_tsv (S1) ---

def test_valid_file_from_read_tsv():
    """valid.tsv read by read_tsv: no problems in S4."""
    df, read_issues = read_tsv(DATA / "valid.tsv")
    assert read_issues == []
    assert check_duplicates(df) == []
