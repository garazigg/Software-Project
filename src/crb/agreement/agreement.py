#A1: match_tokens(df_a, df_b) -> DataFrame
"""Token-level agreement between two annotation files."""

import csv

import pandas as pd

KEYS: list[str] = ["sentence_id", "token_index"]

#A1
def match_tokens(df_a: pd.DataFrame, df_b: pd.DataFrame) -> pd.DataFrame:
    """Align the tokens of two annotation files.

    Both DataFrames must have the columns ``sentence_id``, ``token_index``
    and ``label``. Tokens are matched on ``(sentence_id, token_index)``, so
    the row order of the inputs does not matter.

    Args:
        df_a: Annotations from file A.
        df_b: Annotations from file B.

    Returns:
        A DataFrame with the columns ``sentence_id``, ``token_index``,
        ``label_a`` and ``label_b``, one row per matched token.

    Raises:
        ValueError: If some ``(sentence_id, token_index)`` pairs appear in
            only one of the two files.
    """
    merged = pd.merge(
        df_a,
        df_b,
        on=KEYS,
        how="outer",
        suffixes=("_a", "_b"),
        indicator=True,
    )

    only_a = int((merged["_merge"] == "left_only").sum())
    only_b = int((merged["_merge"] == "right_only").sum())
    if only_a or only_b:
        raise ValueError(
            f"Token mismatch between files: {only_a} token(s) only in A, "
            f"{only_b} token(s) only in B."
        )

    return merged[KEYS + ["label_a", "label_b"]].reset_index(drop=True)



#A2:


def percentage(matched: pd.DataFrame) -> float:
    """Return the percentage of tokens on which both annotators agree.

    Args:
        matched: DataFrame with one row per token and the columns
            ``label_a`` and ``label_b`` (as returned by ``match_tokens``).

    Returns:
        Percentage of rows where ``label_a == label_b``, rounded to
        2 decimals (e.g. ``85.0``).

    Raises:
        ValueError: If ``matched`` has no rows.
    """
    if matched.empty:
        raise ValueError("No tokens to compare")
    same = (matched["label_a"] == matched["label_b"]).sum()
    return round(float(same) / len(matched) * 100, 2)


#A3:
def agree(path_a: str, path_b: str) -> float:
    """Compute the label agreement between two annotation files.

    Both files are TSVs over the same tokens, with the columns
    ``sentence_id``, ``token_index``, ``token`` and ``label``. Tokens are
    matched by ``sentence_id`` + ``token_index``, not by row order.

    Args:
        path_a: Path to the first annotator's TSV file.
        path_b: Path to the second annotator's TSV file.

    Returns:
        Percentage of tokens with the same label, rounded to 2 decimals
        (e.g. ``80.0``).

    Raises:
        ValueError: If the files do not contain the same tokens
            (raised by ``match_tokens``) or contain no tokens
            (raised by ``percentage``).
    """
        # quoting=QUOTE_NONE: a " token is ordinary text, like in Schema S1 (read_tsv), #94.
    df_a = pd.read_csv(path_a, sep="\t", dtype=str, keep_default_na=False, quoting=csv.QUOTE_NONE)
    df_b = pd.read_csv(path_b, sep="\t", dtype=str, keep_default_na=False, quoting=csv.QUOTE_NONE)
    # The real files call the label column "tag" (see Schema S2); match_tokens uses "label".
    df_a = df_a.rename(columns={"tag": "label"})
    df_b = df_b.rename(columns={"tag": "label"})
    matched = match_tokens(df_a, df_b)
    return percentage(matched)
