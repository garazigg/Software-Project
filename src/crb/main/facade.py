
"""Facade: the single door from the Runner to the modules.

The Runner (``Orchestrator``) never imports ``crb.fs``, ``crb.schema`` or ``crb.agreement``
itself. It only talks to a ``Facade``, and the Facade talks to each module through its
interface (see ``interfaces.py``). The adapters below connect each interface to the real
code of each module, without changing that code.
"""

from __future__ import annotations

import csv

import pandas as pd

from crb.agreement import agreement
from crb.fs import bundle as fs_bundle
from crb.fs import log as fs_log
from crb.fs import report as fs_report
from crb.fs import store as fs_store
from crb.main.interfaces import (
    ActionLogger,
    AgreementScorer,
    FileStore,
    SchemaValidator,
)
from crb.schema.checker import SchemaChecker
from crb.schema.issue import Issue


# --- Adapters: one per module ----------------------------------------------------------


class FSAdapter:
    """FileStore interface over the FS module (``crb.fs``)."""

    def can_open(self, path: str) -> bool:
        return fs_store.can_open(path)

    def store(self, path: str) -> str:
        return fs_store.store(path)

    def get_path(self, resource_id: str) -> str:
        return fs_store.get_path(resource_id)

    def write_report(self, data: dict, resource_id: str, name: str = "report") -> str:
        return fs_report.write_report(data, resource_id, name=name)

    def bundle(self, resource_id: str) -> str:
        return fs_bundle.bundle(resource_id)


class SchemaAdapter:
    """SchemaValidator interface over the Schema module (``crb.schema``)."""

    def validate(self, path: str) -> tuple[bool, list[Issue]]:
        checker = SchemaChecker()
        valid = checker.check(path)
        return valid, checker.get_issues()


class LogAdapter:
    """ActionLogger interface over the FS log module."""

    def log_action(
        self, resource_id: str, action: str, detail: str = ""
    ) -> str:
        return fs_log.log_action(resource_id, action, detail)


class AgreementAdapter:
    """AgreementScorer interface over the Agreement module (``crb.agreement``)."""

    def compare(self, path_a: str, path_b: str) -> tuple[list[dict], float]:
        matched = agreement.match_tokens(self._read(path_a), self._read(path_b))
        score = agreement.percentage(matched)
        return matched.to_dict(orient="records"), score

    @staticmethod
    def _read(path: str) -> pd.DataFrame:
        # The real files call the label column "tag" (Schema S2); match_tokens uses "label".
        # quoting=QUOTE_NONE: a " token is ordinary text, like in Schema S1 (read_tsv), #94.
        df = pd.read_csv(
            path, sep="\t", dtype=str, keep_default_na=False, quoting=csv.QUOTE_NONE
        )
        df = df.rename(columns={"tag": "label"})
        return df[agreement.KEYS + ["label"]]


# --- The Facade ------------------------------------------------------------------------


class Facade:
    """One simple entry point to every module of crb.

    By default it uses the real modules. Tests (or a future version) can pass other
    objects, as long as they follow the interfaces in ``interfaces.py``.
    """

    def __init__(
        self,
        fs: FileStore | None = None,
        schema: SchemaValidator | None = None,
        agreement_scorer: AgreementScorer | None = None,
        logger: ActionLogger | None = None,
    ) -> None:
        self.fs: FileStore = fs or FSAdapter()
        self.schema: SchemaValidator = schema or SchemaAdapter()
        self.agreement: AgreementScorer = agreement_scorer or AgreementAdapter()
        self.logger: ActionLogger = logger or LogAdapter()

    # FS
    def can_open(self, path: str) -> bool:
        """Return True if the file exists, is a .tsv file and can be read."""
        return self.fs.can_open(path)

    def store(self, path: str) -> str:
        """Store a read-only copy of the file and return its resource id."""
        return self.fs.store(path)

    def stored_path(self, resource_id: str) -> str:
        """Return the path of the stored copy. Raises FileNotFoundError if unknown."""
        return self.fs.get_path(resource_id)

    def save_report(self, data: dict, resource_id: str, name: str = "report") -> str:
        """Save ``data`` as ``<name>.json`` in the resource folder and return its path."""
        return self.fs.write_report(data, resource_id, name=name)

    def bundle(self, resource_id: str) -> str:
        """ZIP the resource folder and return the ZIP path."""
        return self.fs.bundle(resource_id)

    # Action log
    def log_action(
        self, resource_id: str, action: str, detail: str = ""
    ) -> str:
        """Append an action entry to the resource log."""
        return self.logger.log_action(resource_id, action, detail)

    # Schema
    def validate(self, path: str) -> tuple[bool, list[Issue]]:
        """Run every Schema check on a file: (True, []) when it has no issues."""
        return self.schema.validate(path)

    # Agreement
    def compare(self, path_a: str, path_b: str) -> tuple[list[dict], float]:
        """Match the tokens of two files and return (matched rows, percentage)."""
        return self.agreement.compare(path_a, path_b)
