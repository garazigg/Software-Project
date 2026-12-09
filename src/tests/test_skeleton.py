"""Smoke test: every module of the skeleton can be imported."""

import importlib

import pytest

from crb.schema.issue import Issue

MODULES = [
    "crb.fs.store",
    "crb.fs.report",
    "crb.fs.bundle",
    "crb.schema.issue",
    "crb.schema.checks_S1",
    "crb.schema.checks_S2",
    "crb.schema.checks_S3",
    "crb.schema.checks_S4",
    "crb.schema.checks_S5",
    "crb.schema.checker",
    "crb.agreement.agreement",
    "crb.main.cli",
    "crb.main.orchestrator",
    "crb.main.interfaces",
    "crb.main.facade"
]


@pytest.mark.parametrize("name", MODULES)
def test_module_imports(name):
    importlib.import_module(name)


def test_issue_to_dict():
    issue = Issue(row=3, column="label", type="missing", message="Empty label")
    assert issue.to_dict() == {
        "row": 3,
        "column": "label",
        "type": "missing",
        "message": "Empty label",
    }


def test_issue_is_frozen():
    issue = Issue(row=1, column="token", type="missing", message="Empty token")
    with pytest.raises(AttributeError):
        issue.row = 2