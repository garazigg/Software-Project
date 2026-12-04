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
