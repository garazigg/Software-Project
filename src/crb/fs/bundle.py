
from pathlib import Path
import zipfile


WORKSPACE = Path("workspace")


def bundle(resource_id: str) -> str:
    """
    Create a ZIP archive containing all files in a resource folder.

    The archive includes the stored TSV file, metadata and JSON reports.

    Args:
        resource_id: ID of the stored resource.

    Returns:
        Path of the created ZIP archive.

    Raises:
        ValueError: If the resource folder does not exist
                    or report.json is missing.
    """
    resource_folder = WORKSPACE / resource_id

    if not resource_folder.is_dir():
        raise ValueError(
            f"Resource folder '{resource_id}' does not exist"
        )

    report_path = resource_folder / "report.json"

    if not report_path.is_file():
        raise ValueError(
            f"report.json is missing for resource '{resource_id}'"
        )

    zip_path = WORKSPACE / f"{resource_id}.zip"

    with zipfile.ZipFile(
        zip_path,
        "w",
        compression=zipfile.ZIP_DEFLATED
    ) as zip_file:

        for file_path in resource_folder.iterdir():
            if file_path.is_file():
                zip_file.write(
                    file_path,
                    arcname=file_path.name
                )

    return str(zip_path)
