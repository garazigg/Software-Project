
# fs — FS module

Everything that touches files on disk: open, store, write reports, log actions and make the ZIP. **The original file is never modified.** Standard library only (`pathlib`, `os`, `shutil`, `json`, `zipfile`, `hashlib`).

**Owner:** Ali · **Reviews:** Garazi (G1)

## Files

| File | Functions | Tasks | Tests |
|---|---|---|---|
| `store.py` | `can_open`, `checksum`, `store`, `get_path` | F1, F2, F5 | `tests/test_store.py`, `tests/test_store_checksum.py` |
| `report.py` | `write_report` | F3 | `tests/test_report.py` |
| `bundle.py` | `bundle` | F4 | `tests/test_bundle.py` |
| `log.py` | `log_action` | F6 | `src/tests/test_log.py` |

## What to build

### F1 · `can_open(path: str) -> bool`
True if the path exists, is a file, ends in `.tsv` and can be read. False otherwise. **Never raises.**

### F2 · `store(path: str) -> str` and `get_path(resource_id: str) -> str`
- `WORKSPACE = Path("workspace")`
- `store`: creates an 8-character ID (`uuid4().hex[:8]`), creates `workspace/<id>/`, copies the file there with `shutil.copy2`, makes the copy read-only (`stat.S_IREAD`) and writes `workspace/<id>/metadata.json` with **name, size in bytes and date (ISO 8601)**. Returns the ID.
- `get_path`: returns the path of the stored copy; raises `FileNotFoundError` if the ID does not exist.

### F5 · `checksum(path: str) -> str`
- Calculates the file's SHA-256 checksum using Python's `hashlib`.
- Reads the file in blocks to avoid loading large files entirely into memory.
- Returns the checksum as a hexadecimal string.
- `store()` calculates the checksum of the original file at submission and saves it in `metadata.json` under the key `"sha256"`.
- The original file is never modified.

### F3 · `write_report(data: dict, resource_id: str, name: str = "report") -> str`
Writes `data` to `workspace/<id>/<name>.json` (`indent=2`, `ensure_ascii=False`) and adds a key `"created"` with the date (ISO 8601). Returns the path. Raises `FileNotFoundError` if `workspace/<id>` does not exist. It does not care what the result is: a schema check or an agreement percentage.

### F4 · `bundle(resource_id: str) -> str`
Zips everything in `workspace/<id>/` into `workspace/<id>.zip` with `ZIP_DEFLATED`. This includes the TSV copy, `metadata.json`, JSON reports and `log.jsonl`. Returns the path. Raises `ValueError` (and creates no ZIP) if the folder does not exist or has no `report.json`.

### F6 · `log_action(resource_id: str, action: str, detail: str = "") -> str`
- Appends one JSON entry per action to `workspace/<id>/log.jsonl`.
- Each entry contains a timestamp (ISO 8601), action and detail.
- Supported workflow actions: `submit`, `check`, `agree` and `package`.
- For `submit`, detail includes the input filename and SHA-256 checksum from `metadata.json`.
- For `check`, `agree` and `package`, detail identifies the output file.
- Raises `ValueError` if the resource does not exist.
- Uses JSON Lines format: one JSON object per line.

## Workspace layout

```text
workspace/
├── <id>/
│   ├── <original name>.tsv   read-only copy
│   ├── metadata.json         name, size, date and SHA-256 checksum
│   ├── report.json
│   ├── agreement.json        (only when two files are compared)
│   └── log.jsonl             action history
└── <id>.zip
```

## Tests

Use `tmp_path` and `monkeypatch` so tests never write into the real `workspace/`.

- `test_store.py`: tests file opening, storage and retrieval.
- `test_store_checksum.py`: tests SHA-256 calculation, checksum metadata, original-file preservation and read-only stored copy.
- `test_report.py`: tests report creation.
- `test_bundle.py`: tests ZIP creation, file inclusion and compression.
- `test_log.py`: tests log creation, JSONL entries, appending actions and missing resources.
- `test_orchestrator.py`: tests logging of submit, check, agree and package actions, including log inclusion in the ZIP.
```

**Important:** Maine `src/tests/test_log.py` path wahi rakha hai jo tumhari GitHub repository mein hai.

README save aur commit kar do. Uske baad hum Issue #20 ke acceptance criteria ka final verification karenge.
