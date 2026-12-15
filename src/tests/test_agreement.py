"""Tests for the Agreement module (tasks A1, A2 and A3)."""
 
from pathlib import Path
 
import pandas as pd
import pytest
 
from crb.agreement.agreement import agree, match_tokens, percentage
 
DATA = Path(__file__).parent / "data"
 
 
def make_annotations(rows: list[tuple[str, str, str, str]]) -> pd.DataFrame:
    """Build an annotation DataFrame from (sentence_id, token_index, token, label) rows."""
    return pd.DataFrame(rows, columns=["sentence_id", "token_index", "token", "label"])
 
 
def make_matched(labels_a: list[str], labels_b: list[str]) -> pd.DataFrame:
    """Build a matched DataFrame with only the label_a and label_b columns."""
    return pd.DataFrame({"label_a": labels_a, "label_b": labels_b})
 
 
# --- A1: match_tokens -------------------------------------------------------
 
 
def test_match_tokens_returns_expected_columns():
    df_a = make_annotations([("1", "1", "El", "DET"), ("1", "2", "perro", "NOUN")])
    df_b = make_annotations([("1", "1", "El", "DET"), ("1", "2", "perro", "VERB")])
    matched = match_tokens(df_a, df_b)
    assert list(matched.columns) == ["sentence_id", "token_index", "label_a", "label_b"]
    assert len(matched) == 2
 
 
def test_match_tokens_different_row_order_still_matches():
    df_a = make_annotations([("1", "1", "El", "DET"), ("1", "2", "perro", "NOUN")])
    df_b = make_annotations([("1", "2", "perro", "NOUN"), ("1", "1", "El", "DET")])
    matched = match_tokens(df_a, df_b).sort_values(["sentence_id", "token_index"])
    assert list(matched["label_a"]) == ["DET", "NOUN"]
    assert list(matched["label_b"]) == ["DET", "NOUN"]
 
 
def test_match_tokens_missing_token_raises():
    df_a = make_annotations([("1", "1", "El", "DET"), ("1", "2", "perro", "NOUN")])
    df_b = make_annotations([("1", "1", "El", "DET")])
    with pytest.raises(ValueError, match="1 token\\(s\\) only in A, 0 token\\(s\\) only in B"):
        match_tokens(df_a, df_b)
 
 
# --- A2: percentage ---------------------------------------------------------
 
 
def test_percentage_identical_labels():
    matched = make_matched(["DET", "NOUN", "VERB"], ["DET", "NOUN", "VERB"])
    assert percentage(matched) == 100.0
 
 
def test_percentage_all_different():
    matched = make_matched(["DET", "NOUN", "VERB"], ["NOUN", "VERB", "DET"])
    assert percentage(matched) == 0.0
 
 
def test_percentage_17_of_20():
    labels_a = ["NOUN"] * 20
    labels_b = ["NOUN"] * 17 + ["VERB"] * 3
    assert percentage(make_matched(labels_a, labels_b)) == 85.0
 
 
def test_percentage_empty_raises():
    with pytest.raises(ValueError, match="No tokens to compare"):
        percentage(make_matched([], []))
 
 
# --- A3: agree --------------------------------------------------------------
 
 
def test_agree_returns_80():
    result = agree(str(DATA / "annotator_a.tsv"), str(DATA / "annotator_b.tsv"))
    assert result == 80.0
 
 
def test_agree_missing_token_raises():
    with pytest.raises(ValueError):
        agree(str(DATA / "annotator_a.tsv"), str(DATA / "annotator_b_missing.tsv"))


def test_agree_works_with_tag_column(tmp_path):
    header = "document_id\tsentence_id\ttoken_index\ttoken_id\tform\ttag\tannotation_target\tstart\tend\n"
    file_a = tmp_path / "a.tsv"
    file_b = tmp_path / "b.tsv"
    file_a.write_text(header + "d01\ts0001\t1\tt000001\tAne\tPROPN\t1\t0\t3\n"
                               "d01\ts0001\t2\tt000002\treads\tVERB\t1\t4\t9\n")
    file_b.write_text(header + "d01\ts0001\t1\tt000001\tAne\tPROPN\t1\t0\t3\n"
                               "d01\ts0001\t2\tt000002\treads\tNOUN\t1\t4\t9\n")
    assert agree(str(file_a), str(file_b)) == 50.0


def test_agree_reads_quote_tokens_as_text(tmp_path):
    # Bug #94: a " token must not start a quoted cell.
    rows = [
        "sentence_id\ttoken_index\tform\ttag",
        "s1\t1\tHe\tOTHER",
        's1\t2\t"\tPUNCT',
        "s1\t3\thi\tOTHER",
        's1\t4\t"\tPUNCT',
    ]
    path_a = tmp_path / "a.tsv"
    path_b = tmp_path / "b.tsv"
    path_a.write_text("\n".join(rows) + "\n", encoding="utf-8")
    path_b.write_text("\n".join(rows[:-1] + ['s1\t4\t"\tOTHER']) + "\n", encoding="utf-8")
    assert agree(str(path_a), str(path_b)) == 75.0
