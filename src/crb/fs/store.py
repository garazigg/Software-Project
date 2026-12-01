from pathlib import Path

#F1: can_open(path: str) -> bool
#True if the path exists, is a file, ends in .tsv and can be read. False otherwise. Never raises.
def can_open(path: str) -> bool:
    """Return True if `path` is an existing, readable file ending in `.tsv`.

    Never raises: any error (bad type, permissions, I/O...) yields False.
    """
    try:
        p = Path(path)
        if p.suffix != ".tsv" or not p.is_file():
            return False
        with p.open("r", encoding="utf-8") as f:
            f.read(1)
        return True
    except Exception:
        return False

#F2:...
