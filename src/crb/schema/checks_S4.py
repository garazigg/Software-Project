"""S4: check_duplicates - finds repeated rows and tokens, and checks the order of token_index in each sentence. #Olga

HOW S4 GETS THE DATAFRAME
S4 does not read the file and does not call read_tsv (S1). It receives the finished
DataFrame as an argument: check_duplicates(df). In the program, S6 (SchemaChecker) calls
read_tsv (S1, crb/schema/checks_S1.py) once and passes the same DataFrame to every check
(S2, S3, S4, S5).

The DataFrame from read_tsv has:
  - the columns of the file, every value as text ("1" is the string "1", not the number 1);
  - one extra column "_line": the real line number of each row in the file (header = line 1).
    Blank lines between sentences are skipped but counted, so _line can jump (4 -> 6).

ROW NUMBERS
Use the "_line" column, not "position in the DataFrame + 2": after each blank line the
position and the line in the file are no longer the same.
"""

import pandas

# The rule "positive whole number" is defined once, in S2, and reused here,
# so S2 and S4 always agree on what a valid token_index is.
from crb.schema.checks_S2 import HELPER_COLUMNS, POSITIVE_WHOLE_NUMBER
from crb.schema.issue import Issue  # the "problem card": row, column, type, message


def check_duplicates(df: pandas.DataFrame) -> list[Issue]:
    """S4. Find repeated rows and tokens, and check the order of token_index in each sentence.

    The DataFrame comes from read_tsv() (S1): every value is a string, and it has an extra
    column "_line" with the real line number of each row in the file (header = line 1).
    It must have the columns sentence_id, token_index, token_id and _line
    (S6 runs S4 only when all expected columns exist).

    Returns one Issue per problem (an empty list means no problems), in this order:
      0. Repeated whole row (type "duplicate_row", column "" = the whole row):
         every column of the file (all except _line) is the same as in an earlier row.
         e.g. "row repeats line 3"
         Rows where every cell is empty are skipped (S3 check_missing reports them).
      1. Repeated token_index in a sentence (type "duplicate_token", column "token_index"):
         the same (sentence_id, token_index) pair again. The first row is fine;
         every later row with the same pair gets an Issue.
         e.g. "token_index 2 repeated in sentence s0001 (first on line 3)"
      2. Repeated token_id in the file (type "duplicate_token", column "token_id"):
         e.g. "token_id t000002 repeated (first on line 3)"
      3. Order of token_index in each sentence (type "token_order", column "token_index"):
         the first token of a sentence is 1, every next token is the previous one + 1.
         e.g. 1, 2, 4  -> "token_index 4 follows 2 in sentence s0001, expected 3"
              2, 3     -> "sentence s0001 starts with token_index 2, expected 1"
         Only the row where the order breaks gets an Issue, not every row after it
         (1, 2, 4, 5: one Issue on 4; 5 follows 4 correctly).

    NO DOUBLE REPORTS:
      - A repeated whole row (step 0) is reported only once, as "duplicate_row":
        it is left out of steps 1, 2 and 3. Rows that repeat only some values
        (e.g. the same token_id, another form) are reported in steps 1 and 2.
      - Empty cells (also cells with only spaces) are skipped in steps 1–3;
        step 0 skips only rows where every cell is empty (S3 check_missing reports them).
        (S3 check_missing reports them).
      - A repeated row (step 1) is not checked again in step 3:
        1, 2, 2, 3 gives one Issue (repeat), not a repeat + an order problem.
      - A sentence with an empty or wrongly written token_index ("", "01", "abc") is not
        order-checked at all; S3 and S2 report that cell, and the order of the other
        tokens cannot be judged without it.

    WHAT check_duplicates DOES NOT CHECK (other tasks do, or nobody on purpose):
      - The format of token_index ("01", "1.0" ...)                  -> S2 check_columns
        For S4 "01" and "1" are simply different values.
      - Empty cells                                                  -> S3 check_missing
      - Repeated words in the form column: the same word twice in a sentence is normal.
      - A sentence split into parts (s0001, s0002, then s0001 again): not checked.
        If the second part repeats token_index numbers, step 1 reports them;
        if it continues the numbers (3, 4 ...), nothing is reported.
      - Sentences are identified by sentence_id alone, so sentence_id must be unique
        in the file.
    """
    issues: list[Issue] = []  # problems found, in the order they are found

    # --- Step 0: repeated whole row ---
    # The columns of the file = all DataFrame columns except the helper columns (_line).
    file_columns = [name for name in df.columns if name not in HELPER_COLUMNS]
    # _repeated_rows gives the repeated rows and, for each, the line of the first occurrence.
    # skip_empty="all": a row is skipped only if ALL its cells are empty; a copied row
    # with one empty cell is still a copy.
    row_repeats, row_first = _repeated_rows(df, file_columns, skip_empty="all")
    for line, first in zip(row_repeats["_line"], row_first):
        issues.append(Issue(int(line), "", "duplicate_row", f"row repeats line {first}"))

    # The next steps work without the copied rows, so each copy gives only one Issue.
    rest = df.drop(index=row_repeats.index)

    # --- Step 1: repeated token_index in the same sentence ---
    # skip_empty="any": a row is skipped if ANY of the values used is empty.
    index_repeats, index_first = _repeated_rows(rest, ["sentence_id", "token_index"], skip_empty="any")
    for line, sentence, number, first in zip(index_repeats["_line"], index_repeats["sentence_id"],
                                             index_repeats["token_index"], index_first):
        issues.append(Issue(int(line), "token_index", "duplicate_token",
                            f"token_index {number} repeated in sentence {sentence} "
                            f"(first on line {first})"))

    # --- Step 2: repeated token_id in the whole file ---
    id_repeats, id_first = _repeated_rows(rest, ["token_id"], skip_empty="any")
    for line, token_id, first in zip(id_repeats["_line"], id_repeats["token_id"], id_first):
        issues.append(Issue(int(line), "token_id", "duplicate_token",
                            f"token_id {token_id} repeated (first on line {first})"))

    # --- Step 3: order of token_index in each sentence ---
    # The rows repeated in step 1 are passed on, so they are skipped here.
    issues.extend(_order_issues(rest, skip=index_repeats.index))

    return issues


def _repeated_rows(df: pandas.DataFrame, columns: list[str],
                   skip_empty: str) -> tuple[pandas.DataFrame, pandas.Series]:
    """Return (repeated rows, line of the first occurrence for each of them).

    A row is "repeated" when the values in `columns` already appeared in an earlier row.
    Empty cells (or only spaces) decide which rows are skipped:
      skip_empty="any": skip a row if ANY value in `columns` is empty  (steps 1, 2)
      skip_empty="all": skip a row only if ALL values are empty         (step 0, whole row)
    The underscore at the start of the name means: a helper, used only in this file.

    Example (columns sentence_id + token_index):
        _line  sentence_id  token_index   repeated?  first on line
          2      s0001          1           no
          3      s0001          2           no
          4      s0001          2           yes           3
          6      s0002          2           no      (another sentence)
          7      s0002          ""          skipped (empty: S3)
    """
    # a) Which cells are empty (strip() removes spaces at both ends): one True/False per cell.
    is_empty = pandas.DataFrame({column: df[column].str.strip() == "" for column in columns},
                                index=df.index)
    # Rows to skip: any(axis=1) = at least one empty cell in the row; all(axis=1) = all empty.
    if skip_empty == "any":
        is_skipped = is_empty.any(axis=1)
    else:
        is_skipped = is_empty.all(axis=1)
    filled = df[~is_skipped]

    # b) duplicated() is True for every row whose values already appeared in an earlier row;
    # keep="first" means the first occurrence itself is NOT marked, only the later ones.
    is_repeat = filled.duplicated(subset=columns, keep="first")

    # c) For every row: the _line of the first row with the same values.
    # groupby(columns) puts rows with the same values in one group; transform("first")
    # writes the group's first _line next to every row of the group.
    first_line = filled.groupby(columns)["_line"].transform("first")

    return filled[is_repeat], first_line[is_repeat]


def _order_issues(df: pandas.DataFrame, skip: pandas.Index) -> list[Issue]:
    """Return one Issue for every row where the order of token_index breaks.

    Rule: in each sentence, the first token is 1 and every next token is the previous + 1.
    `skip` = the rows already reported as repeated (step 1); they are left out.

    Example:
        sentence  token_index   result
        s0001         1         OK (first = 1)
        s0001         2         OK (1 + 1)
        s0001         4         Issue: "token_index 4 follows 2 in sentence s0001, expected 3"
        s0001         5         OK (4 + 1)
        s0002         2         Issue: "sentence s0002 starts with token_index 2, expected 1"
        s0003         1         not checked: s0003 has a wrong token_index ("01") below
        s0003        01         (format problem: S2)
    """
    sentence = df["sentence_id"]
    
    # a) Rows that have a sentence_id (empty ones are left to S3).
    has_sentence = sentence.str.strip() != ""
    
    # b) Rows whose token_index is a valid positive whole number (empty cells are not valid).
    is_valid = df["token_index"].str.fullmatch(POSITIVE_WHOLE_NUMBER)
    
    # c) Sentences with at least one empty or invalid token_index: they are not order-checked.
    bad_sentences = sentence[has_sentence & ~is_valid].unique()
    
    # d) Keep the rows to check: with a sentence_id, not in a bad sentence, not a repeat.
    # "~" means "not", "&" means "and"; isin() is True for values found in the given list.
    keep = has_sentence & ~sentence.isin(bad_sentences) & ~df.index.isin(skip)
    checked = df[keep]

    # e) Turn token_index into numbers: as text "10" < "9", as numbers 10 > 9.
    number = checked["token_index"].astype(int)
    
    # f) For every row: the token_index of the row before it IN THE SAME SENTENCE.
    # groupby(sentence_id) makes one group per sentence; shift(1) moves the values one row down,
    # so each row sees the previous value. The first row of a sentence gets NaN (no previous).
    previous = number.groupby(checked["sentence_id"]).shift(1)

    # g) Go through the rows and compare.
    issues = []
    for line, sentence_id, n, p in zip(checked["_line"], checked["sentence_id"], number, previous):
        if pandas.isna(p):
            # First token of the sentence: must be 1.
            if n != 1:
                issues.append(Issue(int(line), "token_index", "token_order",
                                    f"sentence {sentence_id} starts with token_index {n}, expected 1"))
        elif n != int(p) + 1:
            # Any other token: must be the previous one + 1.
            issues.append(Issue(int(line), "token_index", "token_order",
                                f"token_index {n} follows {int(p)} in sentence {sentence_id}, "
                                f"expected {int(p) + 1}"))
    return issues
