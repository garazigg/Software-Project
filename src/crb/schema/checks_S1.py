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
