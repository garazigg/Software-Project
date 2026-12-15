"""Interfaces between the layers (the small circles on the architecture drawing).

Every arrow between two boxes goes through one of these interfaces, so each side only
knows *what* the other side offers, not *how* it is done:

    cli.py  --(RunnerInterface)-->  Orchestrator ("Run")  -->  Facade
    Facade  --(FileStore)-->         crb.fs
    Facade  --(SchemaValidator)-->   crb.schema
    Facade  --(AgreementScorer)-->   crb.agreement
    Facade  --(...)-->               future modules (log #20, kappa #26, ...)

They are ``typing.Protocol`` classes: a class does not need to inherit from them, it only
needs to have the same methods. This makes it easy to give the Facade or the Orchestrator
a fake module in the tests, or to plug in a new module (or a Web front end) later.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from crb.schema.issue import Issue

# --- Results passed between the layers -------------------------------------------------


@dataclass(frozen=True)
class CheckResult:
    """Result of the Schema checks on one stored resource."""

    resource_id: str
    valid: bool
    issues: list[Issue]
    report_path: str


@dataclass(frozen=True)
class AgreementResult:
    """Result of comparing two stored resources (annotator A and annotator B)."""

    resource_a: str
    resource_b: str
    tokens: int
    agreement: float
    disagreements: list[dict] = field(default_factory=list)
    report_path: str = ""


@dataclass(frozen=True)
class FileRun:
    """What the full workflow produced for one file."""

    resource_id: str
    check: CheckResult
    bundle_path: str


@dataclass(frozen=True)
class RunResult:
    """Result of the full workflow: submit -> check -> package for each file,
    plus the agreement when two files (annotator A and B) were given."""

    files: list[FileRun]
    agreement: AgreementResult | None = None


# --- Interfaces between the Facade and each module -------------------------------------


class FileStore(Protocol):
    """What the Facade needs from the FS module."""

    def can_open(self, path: str) -> bool: ...

    def store(self, path: str) -> str: ...

    def get_path(self, resource_id: str) -> str: ...

    def write_report(self, data: dict, resource_id: str, name: str = "report") -> str: ...

    def bundle(self, resource_id: str) -> str: ...

   class ActionLogger(Protocol):
    """What the Facade needs from the logging module."""

    def log_action(
        self, resource_id: str, action: str, detail: str = ""
    ) -> str: ...

class SchemaValidator(Protocol):
    """What the Facade needs from the Schema module."""

    def validate(self, path: str) -> tuple[bool, list[Issue]]: ...


class AgreementScorer(Protocol):
    """What the Facade needs from the Agreement module.

    ``compare`` returns the matched tokens as a list of dicts with the keys
    ``sentence_id``, ``token_index``, ``label_a`` and ``label_b``, and the percentage.
    """

    def compare(self, path_a: str, path_b: str) -> tuple[list[dict], float]: ...


# --- Interface between a user interface (CLI, later Web) and the Runner ----------------


class RunnerInterface(Protocol):
    """What a user interface (cli.py today, a Web page later) can ask the Runner."""

    def submit(self, path: str) -> str: ...

    def check(self, resource_id: str) -> CheckResult: ...

    def agree(self, resource_a: str, resource_b: str) -> AgreementResult: ...

    def package(self, resource_id: str) -> str: ...

    def run(self, path_a: str, path_b: str | None = None) -> RunResult: ...
