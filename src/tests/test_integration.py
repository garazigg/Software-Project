"""Integration test: the whole workflow on the 9-column sample files.

test_orchestrator.py already tests each step with small files from src/tests/data.
This test runs ``crb run`` (Orchestrator().run) once on the real-format sample files
in scripts/sample and checks the three things the user cares about:
the agreement is 80%, the ZIP of file A has all the reports, and the original
files are not changed.
"""

import shutil
import zipfile
from pathlib import Path

from crb.main.orchestrator import Orchestrator

# scripts/sample is two folders above src/tests.
SAMPLE = Path(__file__).resolve().parents[2] / "scripts" / "sample"


def test_run_on_sample_files(tmp_path, monkeypatch):
    """Run the full workflow on annotator_a.tsv and annotator_b.tsv."""
    # Work on copies in a temporary folder, so the test never touches the repository.
    path_a = tmp_path / "annotator_a.tsv"
    path_b = tmp_path / "annotator_b.tsv"
    shutil.copy(SAMPLE / "annotator_a.tsv", path_a)
    shutil.copy(SAMPLE / "annotator_b.tsv", path_b)
    bytes_a = path_a.read_bytes()
    bytes_b = path_b.read_bytes()

    # The FS module writes to ./workspace: keep it inside the temporary folder.
    monkeypatch.chdir(tmp_path)
    result = Orchestrator().run(str(path_a), str(path_b))

    # 1. The two annotators agree on 8 of the 10 tokens.
    assert result.agreement is not None
    assert result.agreement.agreement == 80.0

    # 2. The ZIP of file A contains the reports and the agreement.
    with zipfile.ZipFile(result.files[0].bundle_path) as archive:
        names = set(archive.namelist())
    assert {"report.json", "metadata.json", "agreement.json"} <= names

    # 3. The original files have exactly the same bytes as before.
    assert path_a.read_bytes() == bytes_a
    assert path_b.read_bytes() == bytes_b
