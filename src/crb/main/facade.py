
"""Facade: the single door from the Runner to the modules."""

from __future__ import annotations

import csv
import json
from pathlib import Path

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


# --- Adapters --------------------------------------------------------------------------


class FSAdapter:
    """FileStore interface over the FS module."""

    def can_open(self, path: str) -> bool:
        return fs_store.can_open(path)

    def store(self, path: str) -> str:
        return fs_store.store(path)

    def get_path(self, resource_id: str) -> str:
        return fs_store.get_path(resource_id)

    def get_metadata(self, resource_id: str) -> dict:
        metadata_path = Path(self.get_path(resource_id)).parent / "metadata.json"

        with metadata_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def write_report(self, data: dict, resource_id: str, name: str = "report") -> str:
        return fs_report.write_report(data, resource_id, name=name)

    def bundle(self, resource_id: str) -> str:
        return fs_bundle.bundle(resource_id)


class SchemaAdapter:
    """SchemaValidator interface over the Schema module."""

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
    """AgreementScorer interface over the Agreement module."""

    def compare(self, path_a: str, path_b: str) -> tuple[list[dict], float]:
        matched = agreement.match_tokens(self._read(path_a), self._read(path_b))
        score = agreement.percentage(matched)
        return matched.to_dict(orient="records"), score

    @staticmethod
    def _read(path: str) -> pd.DataFrame:
        # The real files call the label column "tag"; match_tokens uses "label".
        # quoting=QUOTE_NONE: a " token is ordinary text, as in Schema S1.
        df = pd.read_csv(
            path, sep="\t", dtype=str, keep_default_na=False, quoting=csv.QUOTE_NONE
        )
        df = df.rename(columns={"tag": "label"})
        return df[agreement.KEYS + ["label"]]


# --- Facade -----------------------------------------------------------------------------


class Facade:
    """One simple entry point to every CRB module."""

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
        return self.fs.can_open(path)

    def store(self, path: str) -> str:
        return self.fs.store(path)

    def stored_path(self, resource_id: str) -> str:
        return self.fs.get_path(resource_id)

    def get_metadata(self, resource_id: str) -> dict:
        return self.fs.get_metadata(resource_id)

    def save_report(self, data: dict, resource_id: str, name: str = "report") -> str:
        return self.fs.write_report(data, resource_id, name=name)

    def bundle(self, resource_id: str) -> str:
        return self.fs.bundle(resource_id)

    # Action log
    def log_action(
        self, resource_id: str, action: str, detail: str = ""
    ) -> str:
        return self.logger.log_action(resource_id, action, detail)

    # Schema
    def validate(self, path: str) -> tuple[bool, list[Issue]]:
        return self.schema.validate(path)

    # Agreement
    def compare(self, path_a: str, path_b: str) -> tuple[list[dict], float]:
        return self.agreement.compare(path_a, path_b)
