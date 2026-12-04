"""Label check for annotated TSV files: every label must be a UPOS tag.""" #Marta
 
import pandas as pd
 
from crb.schema.issue import Issue
 
# The header is row 1 of the file, so the first data row (position 0) is row 2.
FIRST_DATA_ROW = 2
 
# The 17 Universal Dependencies UPOS tags.
VALID_LABELS = frozenset({
    "ADJ", "ADP", "ADV", "AUX", "CCONJ", "DET", "INTJ", "NOUN", "NUM",
    "PART", "PRON", "PROPN", "PUNCT", "SCONJ", "SYM", "VERB", "X",
})
 
 
def check_labels(df: pd.DataFrame) -> list[Issue]:
    """Check that every label is one of the UPOS tags in VALID_LABELS.
 
    Empty labels are skipped, because check_missing already reports them.
    If the DataFrame has no "label" column, nothing is checked
    (check_columns reports the missing column).
 
    Args:
        df: The file content, read with dtype=str and keep_default_na=False.
 
    Returns:
        One Issue per wrong label, in file order:
        - "inconsistent_label" if the label is valid after .strip().upper()
          (for example "adj" or " ADJ"); the message says the expected label.
        - "unknown_label" otherwise (for example "FOO").
    """
    if "label" not in df.columns:
        return []
 
    labels = df["label"].astype(str)
    normalized = labels.str.strip().str.upper()
 
    # True/False for every row.
    is_empty = normalized == ""
    is_wrong = ~labels.isin(VALID_LABELS) & ~is_empty
    is_fixable = normalized.isin(VALID_LABELS)
 
    issues = []
    # Loop only over the rows with a wrong label (by position, not by index).
    for position in is_wrong.to_numpy().nonzero()[0]:
        label = labels.iloc[position]
        row = int(position) + FIRST_DATA_ROW
        if is_fixable.iloc[position]:
            expected = normalized.iloc[position]
            issues.append(Issue(
                row=row,
                column="label",
                type="inconsistent_label",
                message=f"Label '{label}' should be '{expected}'",
            ))
        else:
            issues.append(Issue(
                row=row,
                column="label",
                type="unknown_label",
                message=f"Unknown label '{label}'",
            ))
    return issues
