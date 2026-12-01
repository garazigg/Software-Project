"""The Issue object: one problem found by a Schema check."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Issue:
    """A single problem found in a TSV file.

    Attributes:
        row: Row number where the problem was found.
        column: Name of the column involved.
        type: Short category of the problem (e.g. "missing", "duplicate").
        message: Human-readable description of the problem.
    """

    row: int
    column: str
    type: str
    message: str

    def to_dict(self) -> dict:
        """Return the issue as a plain dictionary (e.g. for a JSON report)."""
        return asdict(self)