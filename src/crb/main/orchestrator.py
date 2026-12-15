
"""Orchestrator: the "Run" box of the architecture drawing.

It knows the order of the steps and the rules of the workflow.
Every module operation goes through the Facade.
"""

from __future__ import annotations

from pathlib import Path

from crb.main.facade import Facade
from crb.main.interfaces import AgreementResult, CheckResult, FileRun, RunResult


class CRBError(Exception):
    """An error the user can fix (wrong path, unknown id, ...)."""


class Orchestrator:
    """Coordinates the whole workflow of crb through the Facade."""

    def __init__(self, facade: Facade | None = None) -> None:
        self.facade = facade or Facade()

   
def submit(self, path: str) -> str:
    """Store a resource and log its filename and SHA-256 checksum."""
    self._check_can_open(path)
    resource_id = self.facade.store(path)

    metadata = self.facade.get_metadata(resource_id)
    filename = metadata["name"]
    sha256 = metadata["sha256"]

    detail = f"input_file={filename}; sha256={sha256}"
    self.facade.log_action(resource_id, "submit", detail)

    return resource_id


    def check(self, resource_id: str) -> CheckResult:
        """Validate a stored resource, save its report and log the check."""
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

        self.facade.log_action(
            resource_id, "check", f"output_file={Path(report_path).name}"
        )

        return CheckResult(resource_id, valid, issues, report_path)

    def agree(self, resource_a: str, resource_b: str) -> AgreementResult:
        """Compare two resources, save agreement.json in A and log the action."""
        path_a = self._stored_path(resource_a)
        path_b = self._stored_path(resource_b)

        try:
            matched, score = self.facade.compare(path_a, path_b)
        except (KeyError, ValueError) as error:
            raise CRBError(
                f"Cannot compare {resource_a} and {resource_b}: {error}"
            ) from error

        disagreements = [
            row for row in matched if row["label_a"] != row["label_b"]
        ]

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

        self.facade.log_action(
            resource_a,
            "agree",
            f"output_file={Path(report_path).name}; resource_b={resource_b}",
        )

        return AgreementResult(
            resource_a, resource_b, len(matched), score, disagreements, report_path
        )

    def package(self, resource_id: str) -> str:
        """Log the package action before creating the ZIP."""
        self._stored_path(resource_id)

        try:
            # Log BEFORE bundling so log.jsonl is included in the ZIP.
            self.facade.log_action(
                resource_id, "package", "output_file=ZIP"
            )
            return self.facade.bundle(resource_id)

        except ValueError as error:
            raise CRBError(
                f"{error}. Run 'crb check {resource_id}' first."
            ) from error

    def run(self, path_a: str, path_b: str | None = None) -> RunResult:
        """Run the full workflow on one file or two files."""
        paths = [path_a] if path_b is None else [path_a, path_b]

        # Validate all input paths before storing anything.
        for path in paths:
            self._check_can_open(path)

        # Use submit() so each submission is logged.
        ids = [self.submit(path) for path in paths]

        checks = [self.check(resource_id) for resource_id in ids]

        agreement = None
        agreement_error = None

        if len(ids) == 2 and all(result.valid for result in checks):
            try:
                agreement = self.agree(ids[0], ids[1])
            except CRBError as error:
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
            raise CRBError(
                f"Cannot open '{path}': it must be an existing, readable .tsv file."
            )

    def _stored_path(self, resource_id: str) -> str:
        try:
            return self.facade.stored_path(resource_id)
        except FileNotFoundError as error:
            raise CRBError(
                f"Unknown resource id '{resource_id}'."
            ) from error
