
from pathlib import Path
import json
from datetime import datetime


WORKSPACE = Path("workspace")


def write_report(data: dict, resource_id: str, name: str = "report") -> str:
    """
    Save a result as a JSON report in the resource folder.

    Args:
        data: Result data to save.
        resource_id: ID of the stored resource.
        name: Name of the JSON report without its extension.

    Returns:
        Path of the created JSON report.

    Raises:
        FileNotFoundError: If the resource folder does not exist.
    """
    resource_folder = WORKSPACE / resource_id

    if not resource_folder.is_dir():
        raise FileNotFoundError(
            f"Resource ID '{resource_id}' does not exist"
        )

    report_data = data.copy()
    report_data["created"] = datetime.now().isoformat()

    report_path = resource_folder / f"{name}.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(
            report_data,
            file,
            indent=2,
            ensure_ascii=False
        )

    return str(report_path)
