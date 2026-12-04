"""S1. Read TSV and report structure problems. #Olga

read_tsv() reads the file and returns:
    (1) if no structure problems: DataFrame (to be used in other checks) & an empty list of issues (DataFrame, [])
    (2) if any structure problems: no DataFrame & a list of Issues ((None, [issues]))

Row numbers: use the "_line" column (the line number in the file, header = line 1),
not the DataFrame index, because the blank lines between sentences are skipped.

"""

import csv

import pandas

from crb.schema.issue import Issue  # the "problem card": row, column, type, message


def read_tsv(path: str) -> tuple[pandas.DataFrame | None, list[Issue]]:
    """S1. 

    The file is UTF-8, has a header row, one token per row and a blank line
    between sentences. Quote characters are ordinary text (a token can be ").

    Returns (df, []) when the file is readable and every non-blank row has as
    many fields as the header. The DataFrame has every value as a string and an
    extra column "_line" with the line number of each row in the file (the
    header is line 1), so later checks can report the right row.

    Returns (None, issues) otherwise, with one Issue of type "structure" per
    wrong line, or a single Issue with row 0 if the file is empty or not UTF-8.

    WHAT read_tsv CHECKS (each failure is an Issue of type "structure"):
      1. The file is not empty                                -> row 0 (whole file)
      2. The file is valid UTF-8 text                         -> row 0 (whole file)
      3. Every data line has as many fields as the header     -> row = line number in the file
         (none extra, none missing)
      4. Safety net: pandas can read the file after 1-3 pass  -> row 0 (whole file)

    WHAT read_tsv HANDLES WITHOUT REPORTING A PROBLEM:
      - Blank lines between sentences: skipped, but counted in the line numbers.
      - A " token: read as an ordinary character (quoting=csv.QUOTE_NONE).
      - Values are kept exactly as text ("01" stays "01", an empty cell stays "").
      - Adds the column "_line" with the real line number of each row.

    WHAT read_tsv DOES NOT CHECK (other tasks do):
      - The file exists and ends in .tsv                      -> F1 can_open (FS module)
      - Column names; token_index and annotation_target       -> S2 check_columns
      - Empty cells                                           -> S3 check_missing
      - Repeated tokens                                       -> S4 check_duplicates
      - Labels                                                -> S5 check_labels
      Note: the expected number of fields comes from the file's own header,
      not from a fixed 9. A file with a 5-column header and 5 fields on every
      line passes read_tsv (S1); check_columns (S2) then reports the missing columns.
    """
    
    issues: list[Issue] = []    # problems found in the file
    data_lines: list[int] = []  # file line numbers of the data rows (header = line 1)
    expected = 0                # number of fields every data line must have; set from the header below

    # --- First pass: read the raw file line by line to find broken lines ---
    try:
        # Open as UTF-8 explicitly (the Windows default would break "café").
        # newline="" is required by the csv module to handle line endings correctly.
        with open(path, encoding="utf-8", newline="") as f:
            # Split each line on tabs. QUOTE_NONE: " is an ordinary character,
            # not the start of a quoted field (otherwise a " token swallows lines).
            reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)

            # Read the first line: it must be the header (the column names).
            # next() returns None if the file has no lines at all.
            header = next(reader, None)
            if header is None:
                # Empty file: nothing to check. Row 0 = a problem with the whole file.
                return None, [Issue(0, "", "structure", "The file is empty")]
            # Every data line must have as many fields as the header (9 for our files).
            expected = len(header)

            # Go through the remaining lines one by one.
            for fields in reader:
                # A blank line (between sentences) gives an empty list: skip it.
                if not fields:
                    continue
                # Line number in the file, counting the header and blank lines,
                # i.e. the number a person sees in a text editor.
                line = reader.line_num
                # Too many or too few fields: record a structure problem for this line.
                if len(fields) != expected:
                    issues.append(Issue(line, "", "structure",
                                        f"expected {expected} fields, found {len(fields)}"))
                # Remember the line number of every data line (used for "_line" below).
                data_lines.append(line)
    except UnicodeDecodeError:
        # The file is not UTF-8 (e.g. saved as Latin-1): report it instead of crashing.
        return None, [Issue(0, "", "structure", "The file is not valid UTF-8 text")]

    # Broken lines found: return all of them at once and build no table.
    if issues:
        return None, issues

    # --- Second pass: the structure is fine, so build the table with pandas ---
    try:
        df = pandas.read_csv(
            path,
            sep="\t",                # tab-separated
            dtype=str,               # keep every value as text ("01" stays "01")
            keep_default_na=False,   # an empty cell stays "", not NaN
            quoting=csv.QUOTE_NONE,  # same rule as above: " is an ordinary character
            encoding="utf-8",
            skip_blank_lines=True,   # drop the blank lines between sentences
        )
    except (pandas.errors.ParserError, ValueError) as error:
        # Safety net: if pandas still fails, return a problem instead of crashing.
        return None, [Issue(0, "", "structure", f"The file cannot be read: {error}")]

    # Add the real file line number of each row, so later checks report the right row.
    df["_line"] = data_lines
    # Readable file: the table and an empty list of problems.
    return df, []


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


"""Content checks for annotated TSV files (tasks S3 and S5). #Marta
 
Each function receives a DataFrame read with dtype=str and
keep_default_na=False, and returns its own list of Issue objects.
"""
 
import pandas as pd
 
from crb.schema.issue import Issue
 
# The header is row 1 of the file, so the first data row (position 0) is row 2.
FIRST_DATA_ROW = 2
 
 
def check_missing(df: pd.DataFrame) -> list[Issue]:
    """Find the empty cells of an annotated TSV file.
 
    A cell is empty if it is "" or contains only whitespace.
 
    Args:
        df: The file content, read with dtype=str and keep_default_na=False.
 
    Returns:
        One Issue of type "missing_value" per empty cell, in file order
        (row by row, and left to right inside each row). An empty list
        means there are no empty cells.
    """
    # Table of True/False with the same shape as df: True where the cell is empty.
    is_empty = df.apply(lambda column: column.astype(str).str.strip() == "")
 
    # Positions (row, column) of every True cell, in row-by-row order.
    row_positions, column_positions = is_empty.to_numpy().nonzero()
 
    return [
        Issue(
            row=int(row) + FIRST_DATA_ROW,
            column=str(df.columns[col]),
            type="missing_value",
            message="Empty cell",
        )
        for row, col in zip(row_positions, column_positions)
    ]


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



"""S6: SchemaChecker - runs all the Schema checks on one TSV file. #Olga

This is the public part of the Schema module: the Orchestrator (main module) only uses
SchemaChecker().check(path) and get_issues(). It does not call the check functions itself.

S6 is the only place that connects S1 with S2-S5:
read_tsv (S1) reads the file once and builds the DataFrame; S6 passes the same DataFrame
to every check. The checks never read the file themselves.

S6 does not write any check: it only imports the functions and runs them in this order:
    S1 read_tsv          crb/schema/checks_S1.py   (Olga)
    S2 check_columns     crb/schema/checks_S2.py   (Olga)
    S3 check_missing     crb/schema/checks_S3.py   (Marta)
    S4 check_duplicates  crb/schema/checks_S4.py   (Olga)
    S5 check_labels      crb/schema/checks_S5.py   (Marta)

WHEN S6 STOPS AND WHEN IT CONTINUES
    Situation                                What S6 does
    S1 cannot build the DataFrame            stops after S1: S2-S5 are not run
    (empty file, not UTF-8, wrong number
    of fields in a row)
    S2: an expected column is missing        stops after S2: S3, S4, S5 are not run
                                             (they need that column)
    S2: only an unexpected column,           continues: S3, S4, S5 are run
    or no column problem
In every case all issues found so far are kept, so get_issues() shows them.

The file must exist: checking that is done before S6, by the fs module (can_open).
"""

from crb.schema.checks_S1 import read_tsv
from crb.schema.checks_S2 import EXPECTED_COLUMNS, check_columns
from crb.schema.checks_S3 import check_missing
from crb.schema.checks_S4 import check_duplicates
from crb.schema.checks_S5 import check_labels
from crb.schema.issue import Issue  # the "problem card": row, column, type, message


class SchemaChecker:
    """Run all the Schema checks on a TSV file and keep the problems found.

    Usage:
        checker = SchemaChecker()
        ok = checker.check("annotator_01.tsv")   # True = no problems
        issues = checker.get_issues()            # list of Issue (empty = OK)
    """

    def __init__(self) -> None:
        # The problems found by the last check() call; the underscore means "for use inside the class".
        self._issues: list[Issue] = []

    def check(self, path: str) -> bool:
        """Run the checks on the file at `path`; return True if no problems were found.

        The issues of the previous call are removed first, so one SchemaChecker
        can check several files one after the other.
        When it stops early (see the module docstring), it returns False.
        """
        self._issues = []

        # S1: read the file once.
        df, read_issues = read_tsv(path)
        self._issues.extend(read_issues)
        if df is None:
            # The file could not be read into a DataFrame: nothing else can be checked.
            return False

        # S2: column names and number formats.
        self._issues.extend(check_columns(df))
        missing = [name for name in EXPECTED_COLUMNS if name not in df.columns]
        if missing:
            # An expected column is missing (S2 already reported it): S3-S5 need it, so stop.
            return False

        # S3, S4, S5: all get the same DataFrame.
        self._issues.extend(check_missing(df))
        self._issues.extend(check_duplicates(df))
        self._issues.extend(check_labels(df))

        # True only if no check found a problem.
        return not self._issues

    def get_issues(self) -> list[Issue]:
        """Return the problems found by the last check() call (empty list = OK).

        A copy is returned, so changing it outside does not change the checker's own list.
        """
        return list(self._issues)
