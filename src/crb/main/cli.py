"""Command-line entry point (the ``crb`` command), built with ``argparse``.

The CLI is a thin layer: it reads the arguments, calls the Runner through the
``RunnerInterface`` and prints where the results were saved. It never calls the
modules (fs, schema, agreement) itself.

Commands:
    crb submit FILE              store a read-only copy, print its resource id
    crb check ID                 run the Schema checks, write report.json
    crb agree ID_A ID_B          agreement between two stored files, write agreement.json
    crb package ID               ZIP of the resource folder
    crb run FILE [FILE_B]        submit + check (+ agree) + package

Results are written to ``./workspace`` (in the folder where crb is run).

Exit codes:
    0  everything worked and the files have no issues
    1  the command worked, but a file has format issues
    2  wrong command or arguments, or an input that cannot be used (e.g. unknown id)
"""

from __future__ import annotations

import argparse
import sys

from crb.main.interfaces import AgreementResult, CheckResult, RunnerInterface, RunResult
from crb.main.orchestrator import CRBError, Orchestrator

EXIT_OK = 0
EXIT_ISSUES = 1
EXIT_ERROR = 2


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with one sub-command per step."""
    parser = argparse.ArgumentParser(
        prog="crb",
        description="CLARIAH Resource Builder: check annotated TSV files, compare two "
        "annotators and package the results. Results go to ./workspace.",
        epilog="Exit codes: 0 = OK, 1 = the file has format issues, 2 = usage or input error.",
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND", required=True)

    submit = commands.add_parser("submit", help="store a read-only copy of a TSV file")
    submit.add_argument("file", help="path to the TSV file")

    check = commands.add_parser("check", help="run the format checks on a stored file")
    check.add_argument("resource_id", help="id printed by 'crb submit'")

    agree = commands.add_parser("agree", help="agreement between two stored files")
    agree.add_argument("resource_a", help="id of the file of annotator A")
    agree.add_argument("resource_b", help="id of the file of annotator B")

    package = commands.add_parser("package", help="ZIP a checked resource with its reports")
    package.add_argument("resource_id", help="id printed by 'crb submit'")

    run = commands.add_parser(
        "run",
        help="submit, check and package a file (with two files, also the agreement)",
    )
    run.add_argument("file", help="path to the TSV file (annotator A)")
    run.add_argument("file_b", nargs="?", help="optional TSV file of annotator B")

    return parser


def main(argv: list[str] | None = None, runner: RunnerInterface | None = None) -> int:
    """Parse the command-line arguments, run the command and return the exit code."""
    args = build_parser().parse_args(argv)
    runner = runner or Orchestrator()
    try:
        if args.command == "submit":
            resource_id = runner.submit(args.file)
            print(f"Stored {args.file} as resource {resource_id}")
            return EXIT_OK
        if args.command == "check":
            return _print_check(runner.check(args.resource_id))
        if args.command == "agree":
            _print_agreement(runner.agree(args.resource_a, args.resource_b))
            return EXIT_OK
        if args.command == "package":
            print(f"Package: {runner.package(args.resource_id)}")
            return EXIT_OK
        if args.command == "run":
            return _print_run(runner.run(args.file, args.file_b))
    except CRBError as error:
        print(f"crb: error: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_ERROR  # not reached: argparse only accepts the commands above


def _print_check(result: CheckResult) -> int:
    if result.valid:
        print(f"Resource {result.resource_id}: OK, no issues")
    else:
        print(f"Resource {result.resource_id}: {len(result.issues)} issue(s)")
        for issue in result.issues:
            print(f"  row {issue.row}, column {issue.column}: {issue.type} - {issue.message}")
    print(f"Report: {result.report_path}")
    return EXIT_OK if result.valid else EXIT_ISSUES


def _print_agreement(result: AgreementResult) -> None:
    print(
        f"Agreement {result.resource_a} vs {result.resource_b}: "
        f"{result.agreement}% of {result.tokens} tokens"
    )
    for row in result.disagreements:
        print(
            f"  sentence {row['sentence_id']}, token {row['token_index']}: "
            f"A={row['label_a']}, B={row['label_b']}"
        )
    print(f"Report: {result.report_path}")


def _print_run(result: RunResult) -> int:
    code = EXIT_OK
    for file_run in result.files:
        code = max(code, _print_check(file_run.check))
        print(f"Package: {file_run.bundle_path}")
    if result.agreement is not None:
        _print_agreement(result.agreement)
    elif len(result.files) == 2:
        print("Agreement not computed: fix the format issues first.")
    return code


if __name__ == "__main__":
    sys.exit(main())