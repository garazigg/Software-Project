"""Orchestrator: the "Run" box of the architecture drawing.

It knows the *order* of the steps and the rules of the workflow, but not how each step
is done: every step goes through the ``Facade``. The user interfaces (``cli.py`` today,
a Web page later) only use the ``RunnerInterface`` that this class implements.

Order of the steps (``run``):
1. submit:  ``can_open`` + ``store``  -> resource id
2. check:   Schema checks on the stored copy + ``report.json`` (also when there are issues)
3. agree:   only with two files, and only if both are valid -> ``agreement.json``
4. package: ZIP of the resource folder
"""

from __future__ import annotations

from pathlib import Path

from crb.main.facade import Facade
from crb.main.interfaces import AgreementResult, CheckResult, FileRun, RunResult


class CRBError(Exception):
    """An error the user can fix (wrong path, unknown id, ...). The CLI prints it."""


class Orchestrator:
    """Coordinates the whole workflow of crb through the Facade."""

    def __init__(self, facade: Facade | None = None) -> None:
        self.facade = facade or Facade()

    def submit(self, path: str) -> str:
        """Store a read-only copy of a TSV file and return its resource id.

        Raises:
            CRBError: If the file does not exist, is not a .tsv file or cannot be read.
        """
        self._check_can_open(path)
        return self.facade.store(path)

    def check(self, resource_id: str) -> CheckResult:
        """Run the Schema checks on a stored resource and save ``report.json``.

        The report is written also when the file has issues.

        Raises:
            CRBError: If the resource id is unknown.
        """
        path = self._stored_path(resource_id)
        valid, issues = self.facade.validate(path)
        report_path = self.facade.save_report(
            {
                "resource_id": resource_id,
                "file": Path(path).name,
                "valid": valid,
                "issues": [issue.to_dict() for issue in issues],
            },
            resource_id,
        )
        return CheckResult(resource_id, valid, issues, report_path)

    def agree(self, resource_a: str, resource_b: str) -> AgreementResult:
        """Compare two stored resources and save ``agreement.json`` in the folder of A.

        Raises:
            CRBError: If an id is unknown, or the files cannot be compared
                (different tokens, missing columns, no tokens).
        """
        path_a = self._stored_path(resource_a)
        path_b = self._stored_path(resource_b)
        try:
            matched, score = self.facade.compare(path_a, path_b)
        except (KeyError, ValueError) as error:
            raise CRBError(f"Cannot compare {resource_a} and {resource_b}: {error}") from error
        disagreements = [row for row in matched if row["label_a"] != row["label_b"]]
        report_path = self.facade.save_report(
            {
                "resource_a": resource_a,
                "resource_b": resource_b,
                "tokens": len(matched),
                "agreement": score,
                "disagreements": disagreements,
            },
            resource_a,
            name="agreement",
        )
        return AgreementResult(
            resource_a, resource_b, len(matched), score, disagreements, report_path
        )

    def package(self, resource_id: str) -> str:
        """Bundle a checked resource (file, metadata and reports) and return the ZIP path.

        Raises:
            CRBError: If the resource id is unknown or it was not checked yet.
        """
        self._stored_path(resource_id)
        try:
            return self.facade.bundle(resource_id)
        except ValueError as error:
            raise CRBError(f"{error}. Run 'crb check {resource_id}' first.") from error

    def run(self, path_a: str, path_b: str | None = None) -> RunResult:
        """Run the full workflow on one file, or on two files of the same items.

        Every file is opened first (so nothing is stored if one cannot be opened),
        then stored and checked. With two files the agreement is computed before
        packaging, so ``agreement.json`` goes into the ZIP of file A. The agreement is
        only computed when both files pass the Schema checks.
        
        Raises:
            CRBError: If a file cannot be opened (nothing is stored), or if the two files
                cannot be compared (both are still stored, checked and packaged).
        """
        paths = [path_a] if path_b is None else [path_a, path_b]
        for path in paths:
            self._check_can_open(path)
        ids = [self.facade.store(path) for path in paths]
        checks = [self.check(resource_id) for resource_id in ids]

        # If we have two files, we can compute the agreement.
        agreement = None
        agreement_error = None
        if len(ids) == 2 and all(result.valid for result in checks):
            try:
                agreement = self.agree(ids[0], ids[1])
            except CRBError as error:
                # Both files passed the checks, so they are still packaged (#93).
                agreement_error = error

        files = [
            FileRun(resource_id, result, self.package(resource_id))
            for resource_id, result in zip(ids, checks)
        ]
        if agreement_error is not None:
            packages = ", ".join(file_run.bundle_path for file_run in files)
            raise CRBError(
                f"{agreement_error} Both files were still checked and packaged: {packages}"
            ) from agreement_error
        return RunResult(files, agreement)

    def _check_can_open(self, path: str) -> None:
        if not self.facade.can_open(path):
            raise CRBError(f"Cannot open '{path}': it must be an existing, readable .tsv file.")

    def _stored_path(self, resource_id: str) -> str:
        try:
            return self.facade.stored_path(resource_id)
        except FileNotFoundError as error:
            raise CRBError(f"Unknown resource id '{resource_id}'.") from error