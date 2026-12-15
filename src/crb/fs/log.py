
<CodeBlock language="python" editable>
"""Action logging for stored CRB resources."""

from future import annotations

import json
from datetime import datetime
from pathlib import Path

from crb.fs.store import get_path

def log_action(
    resource_id: str, action: str, detail: str = ""
) -> str:
    """Append one action entry to the resource's log.jsonl file.

Raises:
        ValueError: If the resource does not exist.
    """
    try:
        stored_file = Path(get_path(resource_id))
    except (FileNotFoundError, KeyError) as error:
        raise ValueError(f"Unknown resource id: {resource_id}") from error

if not stored_file.exists():
        raise ValueError(f"Unknown resource id: {resource_id}")

    log_path = stored_file.parent / "log.jsonl"

entry = {
        "timestamp": datetime.now().astimezone().isoformat(),
        "action": action,
        "detail": detail,
    }

with log_path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=False) + "\n")

return str(log_path)
</CodeBlock>
