"""S2: check_columns - checks the column names and the format of the number columns. #Olga

HOW S2 GETS THE DATAFRAME
S2 does not read the file and does not call read_tsv (S1). It receives the finished
DataFrame as an argument: check_columns(df). In the program, S6 (SchemaChecker) calls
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

from crb.schema.issue import Issue  # the "problem card": row, column, type, message

# The 9 columns every annotator file must have, in the order of the real files.
# Other modules can import this list: S6 uses it to decide whether to run the other checks.
EXPECTED_COLUMNS = ["document_id", "sentence_id", "token_index", "token_id", "form",
                    "tag", "annotation_target", "start", "end"]

# Helper columns added by read_tsv: they are not in the file, so they are never reported.
HELPER_COLUMNS = ["_line"]

# Positive whole number (token_index): first digit 1-9, then any digits.
#   OK: "1", "12", "1984364767"   wrong: "0", "01", "1.0", "-1", " 3"
POSITIVE_WHOLE_NUMBER = r"[1-9][0-9]*"

# Whole number >= 0 (start, end): exactly "0", or a positive whole number.
#   OK: "0", "5", "108"           wrong: "00", "07", "-1", "3.5"
NON_NEGATIVE_WHOLE_NUMBER = r"0|[1-9][0-9]*"

# Exactly "0" or "1" (annotation_target): [01] is one character, 0 or 1.
#   OK: "0", "1"                  wrong: "10", "1.0", " 1", "yes"
ZERO_OR_ONE = r"[01]"


def check_columns(df: pandas.DataFrame) -> list[Issue]:
    """S2. Check the column names and the format of the number columns.

    The DataFrame comes from read_tsv() (S1): every value is a string, and it has an extra
    column "_line" with the real line number of each row in the file (header = line 1).
    The DataFrame must have "_line"; without it the format checks stop with a KeyError.

    Returns one Issue per problem (an empty list means no problems), in this order:
      1. Column names (type "column_name", row 1 = the header line):
         - every expected column that is missing;
         - every unexpected column ("_line" is ignored).
      2. Format of the values (type "column_format", row = "_line" of that row):
         - token_index:       a positive whole number (1, 2, 3 ...)
         - annotation_target: "0" or "1"
         - start, end:        a whole number >= 0 (0, 1, 2 ...)
      3. Order of start and end (type "column_format", column "end"):
         - end must be greater than start, checked only where both have a valid format.

    WHAT HAPPENS AFTER A COLUMN PROBLEM (step 1):
      S2 does not stop. All column problems are reported at once, in one run:
      - an unexpected column (e.g. "label") is reported, and all checks continue as normal;
      - a missing column is reported once, and only its own format check is skipped
        (there is nothing to check); the other columns are still checked.
      Stopping is decided by S6 (SchemaChecker), not here:
      - an expected column is missing -> S6 stops: S3, S4, S5 are not run (they need it);
      - only an unexpected column     -> S6 continues and runs S3, S4, S5.

    WHAT check_columns DOES NOT CHECK (other tasks do):
      - Empty cells (also cells with only spaces): skipped here  -> S3 check_missing
      - Repeated tokens                                          -> S4 check_duplicates
      - Labels in the tag column                                 -> S5 check_labels
      - The order of the token_index numbers in a sentence (1, 2, 3 ...): only the format
        is checked here; the order will be checked in S4        -> S4 check_duplicates
      - The format of the IDs (document_id, sentence_id, token_id): not checked on purpose,
        because another corpus may use other ID styles.
    """
    issues: list[Issue] = []  # problems found, in the order they are found

    # --- Step 1: column names ---
    # The columns of the file = all DataFrame columns except the helper columns (_line).
    file_columns = [name for name in df.columns if name not in HELPER_COLUMNS]

    # Every expected column that is not in the file: one Issue each, on the header line (row 1).
    for name in EXPECTED_COLUMNS:
        if name not in file_columns:
            issues.append(Issue(1, name, "column_name", f"Missing column '{name}'"))

    # Every column in the file that is not expected: one Issue each, on the header line.
    # (If a column name appears twice, pandas renames the second one, e.g. "tag.1",
    # so it is reported here as unexpected.)
    for name in file_columns:
        if name not in EXPECTED_COLUMNS:
            issues.append(Issue(1, name, "column_name", f"Unexpected column '{name}'"))

    # --- Step 2: format of the number columns ---
    # Each rule is a group of three values: (column, regular expression, description).
    # The description is the end of the message: "<column> '<value>' is not <description>",
    # e.g. "token_index '01' is not a positive whole number".
    format_rules = [
        ("token_index", POSITIVE_WHOLE_NUMBER, "a positive whole number"),
        ("annotation_target", ZERO_OR_ONE, "0 or 1"),
        ("start", NON_NEGATIVE_WHOLE_NUMBER, "a whole number (0 or more)"),
        ("end", NON_NEGATIVE_WHOLE_NUMBER, "a whole number (0 or more)"),
    ]
    # The loop takes the three values of each rule and passes them to _format_issues.
    for column, pattern, description in format_rules:
        # Only if the column exists; a missing column was already reported in step 1,
        # and checking it would stop the program with a KeyError.
        if column in df.columns:
            issues.extend(_format_issues(df, column, pattern, description))

    # --- Step 3: end must be greater than start ---
    # This block only checks that both columns exist (otherwise there is nothing to compare);
    # the comparison itself is done inside _order_issues.
    # extend() adds all the Issues it returns (none if the list is empty).
    if "start" in df.columns and "end" in df.columns:
        issues.extend(_order_issues(df))

    return issues


def _format_issues(df: pandas.DataFrame, column: str, pattern: str,
                   description: str) -> list[Issue]:
    """Return one Issue for every row whose value in `column` does not match `pattern`.

    Empty cells and cells with only spaces are skipped (check_missing reports them),
    so one empty cell does not give two problems in the report.
    The underscore at the start of the name means: a helper, used only in this file.
    One function serves all four number columns; check_columns calls it with each rule.

    Example (column token_index, rule POSITIVE_WHOLE_NUMBER):
        _line   value   is_empty  is_valid  is_bad
          2     "1"     False     True      False
          3     "01"    False     False     True   -> Issue on line 3
          4     ""      True      False     False  (skipped: S3)
          6     "  "    True      False     False  (skipped: S3)
          7     "1.0"   False     False     True   -> Issue on line 7
    """
    # One column of the DataFrame (a pandas Series): all its values, as text.
    values = df[column]
    # True for every cell that is empty or has only spaces (strip() removes spaces at both ends).
    is_empty = values.str.strip() == ""
    # True for every cell whose whole value matches the rule (fullmatch = the whole value, not a part).
    is_valid = values.str.fullmatch(pattern)
    # The bad rows: not empty AND not valid. "~" means "not", "&" means "and".
    # These steps work on all rows at once, without a loop over the rows.
    is_bad = ~is_empty & ~is_valid

    # One Issue per bad row.
    # df.loc[is_bad, "_line"] = the real line numbers of the bad rows (e.g. 3, 7);
    # values[is_bad]           = the bad values themselves     (e.g. "01", "1.0");
    # zip() makes pairs of them: (3, "01"), (7, "1.0").
    # The list comprehension [ ... for ... ] builds one Issue per pair and collects them in a list.
    return [
        Issue(int(line), column, "column_format",
              f"{column} '{value}' is not {description}")
        for line, value in zip(df.loc[is_bad, "_line"], values[is_bad])
    ]


def _order_issues(df: pandas.DataFrame) -> list[Issue]:
    """Return one Issue for every row where end is not greater than start.

    Only rows where start and end both have a valid format are compared;
    the other rows were already reported by the format check, and a value like "abc"
    cannot be compared with a number.

    Example:
        start  end   result
          0     3    OK
          4     4    Issue: "end (4) must be greater than start (4)"
         12     5    Issue: "end (5) must be greater than start (12)"
        abc    10    not compared (already a format problem in start)
    """
    # a) True where both values are valid whole numbers (empty cells do not match, so they are skipped).
    both_valid = (df["start"].str.fullmatch(NON_NEGATIVE_WHOLE_NUMBER)
                  & df["end"].str.fullmatch(NON_NEGATIVE_WHOLE_NUMBER))
    
    # Keep only those rows.
    checked = df[both_valid]
    
    # b) Turn the text into numbers before comparing. As text, "10" < "4" (texts are compared
    # character by character, and "1" comes before "4"); as numbers, 10 > 4.
    start = checked["start"].astype(int)
    end = checked["end"].astype(int)
    
    # c) This is the check "end > start", written the other way round: we look for the rows
    # that break it, where end is equal to or smaller than start (a token has at least one character).
    is_bad = end <= start

    # d) One Issue per bad row, with the real line number from _line.
    return [
        Issue(int(line), "end", "column_format",
              f"end ({e}) must be greater than start ({s})")
        for line, s, e in zip(checked.loc[is_bad, "_line"], start[is_bad], end[is_bad])
    ]
