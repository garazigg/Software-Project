"""Tests for read_tsv (S1) in crb/schema/checks.py.

Run with: python -m pytest -v
pytest finds files named test_*.py and runs every function whose name starts with test_.
assert means "this must be true"; if it is not, the test fails and pytest shows the values.
"""

from pathlib import Path  # builds file paths that work on Windows, Mac and Linux

from crb.schema.checks_S1 import read_tsv # the function we test

# Folder with the small test files, found from where this test file is,
# so the tests work whatever folder you run pytest from.
DATA = Path(__file__).parent / "data"

# The 9 columns of the real annotator files, in order.
COLUMNS = ["document_id", "sentence_id", "token_index", "token_id", "form",
           "tag", "annotation_target", "start", "end"]


def test_valid_file_is_read_with_line_numbers():
    """A correct file (two sentences with a blank line between them) is read without problems."""
    df, issues = read_tsv(DATA / "valid.tsv")
    # No problems were found.
    assert issues == []
    # The table has the 9 real columns plus the helper column _line.
    assert list(df.columns) == COLUMNS + ["_line"]
    # 6 tokens = 6 rows: the blank line did not become a row.
    assert len(df) == 6
    # Real file line numbers: header = line 1, sentence 1 = lines 2-4,
    # blank line 5 is skipped but still counted, sentence 2 = lines 6-8.
    assert list(df["_line"]) == [2, 3, 4, 6, 7, 8]
    # Values stay text: token_index is the string "1", not the number 1.
    assert df.loc[0, "token_index"] == "1"


def test_extra_field_is_a_structure_issue():
    """A line with one field too many (line 3 has 10 fields) is reported with its line number."""
    df, issues = read_tsv(DATA / "broken.tsv")
    # No table is built when the structure is broken.
    assert df is None
    # Exactly one problem was found.
    assert len(issues) == 1
    # It is a structure problem...
    assert issues[0].type == "structure"
    # ...on line 3 of the file...
    assert issues[0].row == 3
    # ...with a message that says what is wrong.
    assert issues[0].message == "expected 9 fields, found 10"


def test_missing_field_is_a_structure_issue():
    """A line with one field missing (line 7 has 8 fields) is reported.

    pandas alone would silently fill the missing field with an empty cell,
    which is why read_tsv counts the fields itself first.
    """
    df, issues = read_tsv(DATA / "short_row.tsv")
    # No table is built.
    assert df is None
    # Exactly one problem: line 7, 8 fields instead of 9.
    # [(i.row, i.message) for i in issues] makes a list of (line, message) pairs.
    assert [(i.row, i.message) for i in issues] == [(7, "expected 9 fields, found 8")]


def test_quote_token_is_one_normal_row():
    """A token that is a single " character is read as one normal row.

    Without quoting=csv.QUOTE_NONE, the " would start a "quoted field" and swallow
    the following lines: this file came back as 3 rows instead of 5.
    """
    df, issues = read_tsv(DATA / "quotes.tsv")
    # No problems were found.
    assert issues == []
    # All 5 tokens are there as 5 rows (not 3).
    assert len(df) == 5
    # The two " tokens are kept as separate tokens ('"' is a one-character string).
    assert list(df["form"]) == ["He", "said", '"', "hi", '"']


def test_empty_file():
    """An empty file gives one structure problem for the whole file (row 0)."""
    df, issues = read_tsv(DATA / "empty.tsv")
    # No table.
    assert df is None
    # Row 0 = a problem with the whole file, not with one line.
    assert issues[0].row == 0
    assert issues[0].type == "structure"


def test_file_that_is_not_utf8(tmp_path):
    """A file that is not UTF-8 gives a clear problem instead of crashing.

    tmp_path is a pytest "fixture": a temporary folder that pytest creates for this
    test and deletes afterwards. Naming it in the brackets is enough to get it.
    """
    # Create a small file in the temporary folder, saved as Latin-1:
    # there "é" is one byte that is not valid UTF-8.
    path = tmp_path / "latin1.tsv"
    path.write_bytes("form\ttag\ncafé\tNOUN\n".encode("latin-1"))
    df, issues = read_tsv(path)
    # No table, and one problem for the whole file (row 0).
    assert df is None
    assert issues[0].row == 0
