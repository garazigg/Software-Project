
from pathlib import Path
import os
import shutil
import json
import uuid
import stat
import hashlib
from datetime import datetime


WORKSPACE = Path("workspace")


def can_open(path: str) -> bool:
    """Check whether an existing TSV file can be opened for reading."""
    try:
        file_path = Path(path)

        if not file_path.exists():
            return False

        if not file_path.is_file():
            return False

        if file_path.suffix.lower() != ".tsv":
            return False

        if not os.access(file_path, os.R_OK):
            return False

        with open(file_path, "r", encoding="utf-8"):
            pass

        return True

    except (OSError, ValueError, TypeError):
        return False


def checksum(path: str) -> str:
    """
    Calculate the SHA-256 checksum of a file.

    Reads the file in blocks to avoid loading large files into memory.
    """
    sha256_hash = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            sha256_hash.update(block)

    return sha256_hash.hexdigest()


def store(path: str) -> str:
    """
    Store a read-only copy of a file and its metadata.

    The original file is never modified.
    Its SHA-256 checksum is recorded at submission.

    Args:
        path: Path to the source file.

    Returns:
        The 8-character resource ID.
    """
    file_path = Path(path)

    resource_id = uuid.uuid4().hex[:8]

    resource_folder = WORKSPACE / resource_id
    resource_folder.mkdir(parents=True)

    stored_file = resource_folder / file_path.name

    # Calculate checksum of the original file at submission.
    file_checksum = checksum(str(file_path))

    shutil.copy2(file_path, stored_file)

    # Make the stored copy read-only.
    stored_file.chmod(stat.S_IREAD)

    metadata = {
        "name": file_path.name,
        "size": stored_file.stat().st_size,
        "date": datetime.now().isoformat(),
        "sha256": file_checksum
    }

    metadata_path = resource_folder / "metadata.json"

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2, ensure_ascii=False)

    return resource_id


def get_path(resource_id: str) -> str:
    """
    Return the path of a previously stored file.

    Args:
        resource_id: The resource's unique ID.

    Returns:
        The path of the stored file.

    Raises:
        FileNotFoundError: If the resource or stored file does not exist.
    """
    resource_folder = WORKSPACE / resource_id

    if not resource_folder.is_dir():
        raise FileNotFoundError(
            f"Resource ID '{resource_id}' does not exist"
        )

    metadata_path = resource_folder / "metadata.json"

    if not metadata_path.is_file():
        raise FileNotFoundError(
            f"Metadata for resource '{resource_id}' does not exist"
        )

    with open(metadata_path, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    stored_file = resource_folder / metadata["name"]

    if not stored_file.is_file():
        raise FileNotFoundError(
            f"Stored file for resource '{resource_id}' does not exist"
        )

    return str(stored_file)
