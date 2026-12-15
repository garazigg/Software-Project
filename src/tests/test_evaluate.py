"""Tests for the baseline of scripts/evaluate.py (#79)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "scripts" / "sample"
DATA = Path(__file__).resolve().parent / "data"

# scripts/ is not a package, so the script is loaded from its path.
_spec = importlib.util.spec_from_file_location("evaluate", ROOT / "scripts" / "evaluate.py")
evaluate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(evaluate)


def test_chance_agreement_of_the_sample_pair():
    # Both annotators use PROPN, VERB, PUNCT 2/10 times and 4 other labels 1/10:
    # 3 * 0.2 * 0.2 + 4 * 0.1 * 0.1 = 0.16
    assert evaluate.chance_agreement(SAMPLE / "annotator_a.tsv", SAMPLE / "annotator_b.tsv") == 16.0


def test_chance_agreement_is_100_when_both_use_one_label(tmp_path):
    rows = "sentence_id\ttoken_index\tlabel\ns1\t1\tNOUN\ns1\t2\tNOUN\n"
    a, b = tmp_path / "a.tsv", tmp_path / "b.tsv"
    a.write_text(rows, encoding="utf-8")
    b.write_text(rows, encoding="utf-8")
    assert evaluate.chance_agreement(a, b) == 100.0


def test_naive_check_misses_label_errors_but_crb_finds_them():
    path = SAMPLE / "annotator_errors.tsv"
    assert evaluate.naive_check(path) == 0
    rows = evaluate.evaluate_run(path, None)
    assert sum(rows[0]["counts"].values()) == 3


def test_naive_check_finds_a_file_that_does_not_open():
    assert evaluate.naive_check(DATA / "broken.tsv") == 1


def test_main_prints_the_baseline(capsys):
    assert evaluate.main([]) == 0
    output = capsys.readouterr().out
    assert "BASELINE (without crb) vs crb" in output
    assert "16.0" in output
