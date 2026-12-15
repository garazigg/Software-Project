# CRB 1.0.0 — Release Notes

**Release:** 1.0.0  
**Project:** CLARIAH Resource Builder (CRB)  
**Status:** Final release  
**Date:** 15 December 2026

## 1. Overview

CLARIAH Resource Builder (CRB) 1.0.0 is a local tool designed to help data stewards manage and validate linguistic annotation files.

It provides both a command-line interface (CLI) and a web interface. Users can submit TSV annotation files, validate their structure and content, calculate agreement between two annotators, generate reports, and package resources into ZIP files.

Version 1.0.0 delivers the main workflow for working with annotation files, while some advanced features remain planned for future releases.

## 2. Main Features

CRB 1.0.0 provides the following functionality:

- **Resource submission:** Stores a read-only copy of the original TSV file.
- **Schema validation:** Checks annotation files using five validation checks (S1–S5).
- **Agreement analysis:** Calculates percentage agreement between two annotators and identifies tokens where their annotations differ.
- **Reporting:** Generates JSON reports, including `report.json` and `agreement.json`.
- **ZIP packaging:** Packages the original file, metadata and available reports.
- **CLI:** Supports `submit`, `check`, `agree`, `package` and `run` commands.
- **Web interface:** Provides a browser-based interface using FastAPI, running locally.

### Supported TSV Format

The tool expects TSV files containing nine columns:

`document_id, sentence_id, token_index, token_id, form, tag, annotation_target, start, end`

The supported annotation labels are:

`NOUN, PROPN, VERB, ADJ, ADV, OTHER, PUNCT`

## 3. Installation and Running

### Requirements

- Python 3.12 or later is the recommended environment.
- Install the project dependencies from the repository root.

```bash
pip install -e ".[dev]"
```

### Command-Line Interface

For a source checkout, set the Python path in PowerShell:

```powershell
$env:PYTHONPATH = "src"
```

Run the complete workflow with one or two TSV files:

```bash
python -m crb.main.cli run scripts/sample/annotator_a.tsv scripts/sample/annotator_b.tsv
```

The main CLI commands are:

- `submit FILE.tsv` — stores a resource.
- `check ID` — validates a stored resource.
- `agree ID_A ID_B` — calculates agreement between two resources.
- `package ID` — creates a ZIP package after validation.
- `run FILE.tsv [FILE_B.tsv]` — runs the workflow directly.

### Web Interface

Start the local web server:

```bash
python -m uvicorn crb.api.app:app --reload
```

Open the following address in a browser:

`http://127.0.0.1:8000`

API documentation is available at:

`http://127.0.0.1:8000/docs`

The web interface supports file submission, schema validation, agreement analysis, resource management, reports and downloads.

**Web upload limit:** 10 MB per file. Larger files can be processed through the CLI, which has no documented file-size limit.

## 4. Advantages of Version 1.0.0

The main strengths of this release are:

- Provides both CLI and web-based access.
- Detects common annotation file format and content problems through S1–S5.
- Identifies missing values, invalid labels, duplicate records and token-order issues.
- Calculates percentage agreement between two valid annotation files.
- Shows the tokens where annotators disagree.
- Keeps the original input files unchanged by storing read-only copies.
- Generates machine-readable JSON reports.
- Allows users to download ZIP packages containing the original resource and available reports.
- Supports a complete workflow through a single CLI command.

## 5. Known Limitations

The following limitations apply to version 1.0.0:

1. **TSV only:** CSV and JSONL input formats are not supported.
2. **Percentage agreement only:** Cohen's kappa is not implemented.
3. **Limited agreement detail:** Per-label agreement statistics are not available.
4. **No SHA-256 metadata checksum:** The original is stored as a read-only copy, but its SHA-256 checksum is not recorded in `metadata.json`.
5. **No action log:** User operations are not recorded in a dedicated action log.
6. **Limited metadata:** The current metadata contains the resource name, size and date. Format and submitter information are not included.
7. **Local use only:** The web interface runs on localhost. There are no user accounts or multi-user permissions, and resources are not automatically uploaded to the CLARIAH repository.
8. **Web file-size limit:** Web uploads are limited to 10 MB. The CLI has no documented size limit.
9. **Invalid files can still be packaged:** A file with format issues can still produce a ZIP containing its report. Users must check the validation result before using the resource.
10. **Agreement requires valid files:** Agreement analysis should be performed only after both files pass validation.

**Additional technical note:** The technical report records a possible agreement-calculation issue when TSV tokens contain double-quote (`"`) characters. Its fix was not confirmed in the available final documentation and testing record. Files containing such tokens should therefore be treated with caution when interpreting agreement results.

## 6. Future Work

The following features were not included in version 1.0.0 and remain possible future improvements:

- SHA-256 checksum recording in metadata.
- Action logging and inclusion of the log in ZIP packages.
- Cohen's kappa for agreement analysis.
- Per-label agreement statistics.
- Additional metadata fields, including format and submitter.
- Support for additional input formats.
- Improved handling of larger files.
- User accounts, permissions and multi-user functionality.
- Integration with the CLARIAH repository.
- Further improvements to reporting and resource management.

## 7. Testing and Evaluation

The final version was manually tested on 15 December 2026, using version 1.0.0 on the `main` branch after fixes #92, #93 and #94.

The final manual testing results were:

| Test area | Test cases | Passed |
|---|---:|---:|
| Command-Line Interface | 21 | 21 |
| Web Interface | 16 | 16 |
| **Total** | **37** | **37** |

All 37 final manual test cases passed.

The evaluation also demonstrated that CRB can identify annotation problems that a basic inspection may miss. For example, in the sample error file, the basic check found no problems, while CRB identified three issues: one empty cell and two incorrect labels.

Testing also confirmed that the original sample files remained unchanged.

## 8. Responsible Use and Data Protection

Users should follow these practices when working with CRB:

- Use annotation files only when they have permission to process them.
- Keep original annotation files unchanged.
- Review validation reports before using or sharing processed resources.
- Check agreement results carefully, particularly when files contain unusual token characters.
- Do not commit real annotation data, uploaded resources or generated workspace files to Git.
- Keep sensitive or restricted corpus data outside the public repository.
- Review the relevant dataset licence and access conditions before sharing any output.

CRB is a local resource-management and validation tool. It does not replace human review of linguistic annotations.

## 9. Release Summary

CRB 1.0.0 delivers a working end-to-end workflow for submitting, validating, comparing and packaging TSV annotation resources through both CLI and web interfaces.

The release passed all 37 final manual test cases. Advanced agreement measures, checksum metadata, action logging and broader integration features remain outside the scope of this version.

**CRB 1.0.0 provides a functional foundation for annotation resource management, with clearly identified limitations and opportunities for future development.**
