"""Tests for the command line (crb.main.cli), end to end and with a fake Runner."""

from pathlib import Path

import pytest

from crb.main.cli import main
from crb.main.interfaces import CheckResult
from crb.main.orchestrator import CRBError

DATA = Path(__file__).parent / "data"
VALID = str(DATA / "valid.tsv")
VALID_B = str(DATA / "valid_b.tsv")
ERRORS = str(DATA / "annotator_04_errors.tsv")


@pytest.fixture(autouse=True)
def in_tmp_folder(tmp_path, monkeypatch):
    # The FS module writes to ./workspace: keep it inside a temporary folder.
    monkeypatch.chdir(tmp_path)


# --- End to end, with the real modules -------------------------------------------------


def test_run_valid_file(capsys):
    assert main(["run", VALID]) == 0
    out = capsys.readouterr().out
    assert "OK, no issues" in out
    assert "Report:" in out
    assert "Package:" in out


def test_run_file_with_issues_returns_1(capsys):
    assert main(["run", ERRORS]) == 1
    assert "issue(s)" in capsys.readouterr().out


def test_run_two_files_prints_agreement(capsys):
    assert main(["run", VALID, VALID_B]) == 0
    assert "83.33% of 6 tokens" in capsys.readouterr().out


def test_step_by_step(capsys):
    assert main(["submit", VALID]) == 0
    resource_id = capsys.readouterr().out.split()[-1]
    assert main(["check", resource_id]) == 0
    assert main(["package", resource_id]) == 0
    assert f"{resource_id}.zip" in capsys.readouterr().out


def test_agree_command(capsys):
    main(["submit", VALID])
    id_a = capsys.readouterr().out.split()[-1]
    main(["submit", VALID_B])
    id_b = capsys.readouterr().out.split()[-1]
    assert main(["agree", id_a, id_b]) == 0
    out = capsys.readouterr().out
    assert "83.33%" in out
    assert "agreement.json" in out


def test_unknown_id_returns_2(capsys):
    assert main(["check", "unknown1"]) == 2
    assert "Unknown resource id" in capsys.readouterr().err


def test_missing_file_returns_2(capsys):
    assert main(["submit", "does_not_exist.tsv"]) == 2
    assert "Cannot open" in capsys.readouterr().err


@pytest.mark.parametrize("argv", [[], ["unknown"], ["check"], ["agree", "only_one"]])
def test_wrong_arguments_show_usage(argv, capsys):
    with pytest.raises(SystemExit) as error:
        main(argv)
    assert error.value.code == 2
    assert "usage: crb" in capsys.readouterr().err


def test_help_shows_every_command(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--help"])
    assert error.value.code == 0
    out = capsys.readouterr().out
    for command in ["submit", "check", "agree", "package", "run"]:
        assert command in out


# --- Only the CLI, with a fake Runner (no files written) -------------------------------


class FakeRunner:
    def submit(self, path):
        return "abcd1234"

    def check(self, resource_id):
        return CheckResult(resource_id, True, [], "workspace/abcd1234/report.json")

    def agree(self, resource_a, resource_b):
        raise CRBError("fake error")

    def package(self, resource_id):
        return "workspace/abcd1234.zip"

    def run(self, path_a, path_b=None):
        raise NotImplementedError


def test_cli_only_talks_to_the_runner(capsys):
    runner = FakeRunner()
    assert main(["submit", "x.tsv"], runner=runner) == 0
    assert main(["check", "abcd1234"], runner=runner) == 0
    assert main(["package", "abcd1234"], runner=runner) == 0
    out = capsys.readouterr().out
    assert "abcd1234" in out
    assert "workspace/abcd1234/report.json" in out
    assert "workspace/abcd1234.zip" in out
    assert not Path("workspace").exists()


def test_cli_prints_runner_errors(capsys):
    assert main(["agree", "a", "b"], runner=FakeRunner()) == 2
    assert "crb: error: fake error" in capsys.readouterr().err