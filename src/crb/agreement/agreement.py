#A1: match_tokens(df_a, df_b) -> DataFrame
"""Token-level agreement between two annotation files."""

import pandas as pd

KEYS: list[str] = ["sentence_id", "token_index"]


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
