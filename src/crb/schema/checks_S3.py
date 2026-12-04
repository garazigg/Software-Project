"""Content checks for annotated TSV files (tasks S3 and S5). #Marta
 
Each function receives a DataFrame read with dtype=str and
keep_default_na=False, and returns its own list of Issue objects.
"""
 
import pandas as pd
 
from crb.schema.checks_S2 import HELPER_COLUMNS
from crb.schema.issue import Issue
 

 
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
    file_columns = [name for name in df.columns if name not in HELPER_COLUMNS]
    is_empty = df[file_columns].apply(lambda column: column.astype(str).str.strip() == "")
 
    # Positions (row, column) of every True cell, in row-by-row order.
    row_positions, column_positions = is_empty.to_numpy().nonzero()
 
    return [
        Issue(
            row=int(df["_line"].iloc[row]),
            column=file_columns[col],
            type="missing_value",
            message="Empty cell",
        )
        for row, col in zip(row_positions, column_positions)
    ]
