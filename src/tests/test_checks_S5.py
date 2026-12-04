"""Tests for S5 check_labels (crb/schema/checks_S5.py)."""

import pandas

from crb.schema.checks_S1 import read_tsv
from crb.schema.checks_S5 import VALID_LABELS, check_labels
from crb.schema.issue import Issue

COLUMNS = ["document_id", "sentence_id", "token_index", "token_id", "form",
           "tag", "annotation_target", "start", "end"]


def make_tag_df(tags: list[str]) -> pandas.DataFrame:
    """Build a DataFrame like the one read_tsv returns, one token per tag (lines 2, 3, ...)."""
    rows = [["d1", "s0001", str(i), f"t{i:06d}", "word", tag, "1", "0", "4"]
            for i, tag in enumerate(tags, start=1)]
    df = pandas.DataFrame(rows, columns=COLUMNS, dtype=str)
    df["_line"] = list(range(2, len(tags) + 2))
    return df


def test_valid_labels_has_the_17_upos_tags():
    assert len(VALID_LABELS) == 17
    assert {"ADJ", "NOUN", "VERB", "PROPN", "X"} <= VALID_LABELS


def test_all_valid():
    assert check_labels(make_tag_df(sorted(VALID_LABELS))) == []


def test_lowercase_is_inconsistent():
    assert check_labels(make_tag_df(["DET", "adj"])) == [
        Issue(3, "tag", "inconsistent_label", "Label 'adj' should be 'ADJ'")
    ]


def test_spaces_are_inconsistent():
    issues = check_labels(make_tag_df([" ADJ", "NOUN "]))
    assert [i.type for i in issues] == ["inconsistent_label", "inconsistent_label"]
    assert "'ADJ'" in issues[0].message
    assert "'NOUN'" in issues[1].message


def test_unknown_label():
    assert check_labels(make_tag_df(["FOO"])) == [
        Issue(2, "tag", "unknown_label", "Unknown label 'FOO'")
    ]


def test_empty_labels_are_skipped():
    assert check_labels(make_tag_df(["", "   ", "NOUN"])) == []


def test_mixed_in_file_order():
    issues = check_labels(make_tag_df(["NOUN", "verb", "FOO", "", "PUNCT"]))
    assert [(i.row, i.type) for i in issues] == [(3, "inconsistent_label"), (4, "unknown_label")]


def test_without_tag_column():
    df = make_tag_df(["NOUN"]).drop(columns="tag")
    assert check_labels(df) == []


def test_with_read_tsv(tmp_path):
    # Blank line between sentences: the wrong label is on line 4.
    path = tmp_path / "labels.tsv"
    path.write_text(
        "\t".join(COLUMNS) + "\n"
        + "d1\ts0001\t1\tt000001\tThe\tDET\t1\t0\t3\n"
        + "\n"
        + "d1\ts0002\t1\tt000002\tcat\tnoun\t1\t4\t7\n",
        encoding="utf-8",
    )
    df, read_issues = read_tsv(str(path))
    assert read_issues == []
    assert check_labels(df) == [
        Issue(4, "tag", "inconsistent_label", "Label 'noun' should be 'NOUN'")
    ]
