from contextlib import closing
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import typer
from rich import print as rich_print
from typer.core import TyperGroup

import tioj_problem_tools.helper as helper
import tioj_problem_tools.problem_handler as problem_handler
from tioj_problem_tools import __version__, env
from tioj_problem_tools.config import init_config as initialize_config
from tioj_problem_tools.config import require_configuration, settings
from tioj_problem_tools.exceptions import TIOJError
from tioj_problem_tools.problem_handler.download import download_problem
from tioj_problem_tools.problem_handler.problem import ProblemFormat
from tioj_problem_tools.session import open_session
from tioj_problem_tools.submit import get_compilers, submit_submission


class ErrorHandlingGroup(TyperGroup):
    """Translate application errors into CLI messages and exit codes."""

    def invoke(self, ctx: typer.Context):
        try:
            return super().invoke(ctx)
        except TIOJError as exc:
            rich_print(f"[bold red]Error: [/bold red]{exc}")
            raise typer.Exit(exc.exit_code) from exc


app = typer.Typer(cls=ErrorHandlingGroup)

ProblemFormatOption = Annotated[
    ProblemFormat,
    typer.Option(
        "--format",
        help="Problem package format. Auto prefers TPS metadata when both are present.",
    ),
]


def show_version(value: bool) -> None:
    if value:
        typer.echo(f"tioj {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=show_version,
        is_eager=True,
        help="Show the installed version and exit.",
    ),
) -> None:
    """Prepare TPS and TMT CMS batch problems and work with TIOJ."""


@app.command()
def init_config() -> None:
    """Copy the bundled example configuration without overwriting existing files."""
    created, skipped = initialize_config(Path(env.CONFIGS_DIR))
    helper.throw_info(f"Configuration directory: {env.CONFIGS_DIR}")
    if created:
        helper.throw_info("Created: " + ", ".join(created))
    if skipped:
        helper.throw_info("Kept existing: " + ", ".join(skipped))


@app.command()
def whoami():
    """
    To test whether user can successfully login to TIOJ.
    """
    with closing(open_session()) as tioj:
        helper.throw_info(f"You are: [bold]{tioj.whoami()}[/bold]")


@app.command()
def isadmin():
    """
    To verify whether the account has admin permission.
    """
    with closing(open_session()) as tioj:
        if tioj.isadmin():
            helper.throw_info("You have admin permission!")
        else:
            helper.throw_info("You don't have admin permission!")


@app.command()
def create_empty_problem(
    number: int = typer.Argument(1, help="The number of created empty problem(s)."),
):
    """
    Create one or more empty problem(s) on TIOJ. Need admin permission.
    """
    with closing(open_session(require_admin=True)) as tioj:
        for _ in range(number):
            problem_handler.create_empty_problem(tioj, settings)


def resolve_update_options(options: dict[str, bool | None]) -> dict[str, bool]:
    """Resolve the tri-state --update-*/--no-update-* switches of upload_problem, where
    None means the switch was not given on the command line.
    - none of them given: every part is updated;
    - only --update-* given: only the mentioned parts are updated;
    - only --no-update-* given: every part but the mentioned ones is updated;
    - both styles given: an error, since the intent is ambiguous.

    Returns: A dict mapping every option name to whether that part should be
    updated.
    """
    selected = [name for name, value in options.items() if value is True]
    excluded = [name for name, value in options.items() if value is False]

    if selected and excluded:
        helper.throw_error(
            "Cannot mix "
            + ", ".join(f"--update-{name.replace('_', '-')}" for name in selected)
            + " with "
            + ", ".join(f"--no-update-{name.replace('_', '-')}" for name in excluded)
            + ". Use only one of the two styles."
        )

    if selected:
        return {name: name in selected for name in options}
    if excluded:
        return {name: name not in excluded for name in options}
    return {name: True for name in options}


@app.command()
def delete_problem(
    problem_id: str = typer.Argument(..., help="The TIOJ problem id."),
    yes: bool = typer.Option(
        False, "--yes", "-y", help="Skip the confirmation prompt."
    ),
):
    """
    Remove all the content of a TIOJ problem while keeping the problem id, which resets it to an empty problem. Need admin permission.
    """
    if not problem_id.isdigit():
        helper.throw_error("problem_id must be digits")
    problem_id = str(int(problem_id))

    with closing(open_session(require_admin=True)) as tioj:
        if not yes:
            typer.confirm(
                f"This will erase everything in TIOJ problem {problem_id}. Continue?",
                abort=True,
            )

        problem_handler.delete_problem(problem_id, tioj, settings)


@app.command()
def delete_submission(
    submission_id: str = typer.Argument(..., help="The TIOJ submission id."),
    check_submitter: bool = typer.Option(
        True,
        help="Refuse to delete a submission that was made by an account other than the one logged in. --no-check-submitter deletes it anyway.",
    ),
    yes: bool = typer.Option(
        False, "--yes", "-y", help="Skip the confirmation prompt."
    ),
):
    """
    Delete a submission from TIOJ. Need admin permission.
    """
    if not submission_id.isdigit():
        helper.throw_error("submission_id must be digits")
    submission_id = str(int(submission_id))

    with closing(open_session(require_admin=True)) as tioj:
        # Asked for only once the submission has been found and its submitter has been approved of,
        # so that a submission that is about to be left alone is never asked about.
        def confirm(submitter):
            made_by = f" made by {submitter}" if submitter else ""
            return typer.confirm(
                f"This will delete TIOJ submission {submission_id}{made_by} for good. Continue?",
                abort=True,
            )

        problem_handler.delete_submission(
            submission_id, tioj, settings, check_submitter, None if yes else confirm
        )


class DownloadFormat(StrEnum):
    TPS = "tps"
    TMT = "tmt"


@app.command()
def download(
    problem_id: str = typer.Argument(..., help="TIOJ problem ID."),
    prob_dir: Path = typer.Argument(
        ..., help="New directory for the downloaded package."
    ),
    problem_format: DownloadFormat = typer.Option(
        ...,
        "--format",
        help="Output package format.",
    ),
):
    """Download a TIOJ problem. Requires admin permission."""
    with closing(open_session(require_admin=True)) as tioj:
        download_problem(
            tioj, settings, problem_id, prob_dir, ProblemFormat(problem_format)
        )
    helper.throw_info(f"Downloaded problem {problem_id} to {prob_dir}.")


@app.command()
def upload_problem(
    prob_dir: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=False,
        help="Path to a TPS or TMT CMS batch problem directory.",
    ),
    problem_id: str = typer.Argument(
        "",
        help="The corresponding TIOJ problem id. Leave blank if you want to use 'tioj_problem_id' in problem.json; Use 'new' to upload the problem to a new empty problem.",
    ),
    problem_format: ProblemFormatOption = ProblemFormat.AUTO,
    update_metadata: bool | None = typer.Option(
        None, help="Update the problem metadata and statements."
    ),
    update_sample: bool | None = typer.Option(
        None, help="Update the sample testcases."
    ),
    update_checker: bool | None = typer.Option(None, help="Update the checker."),
    update_grader: bool | None = typer.Option(
        None, help="Update the header and grader."
    ),
    update_testdata: bool | None = typer.Option(
        None,
        help="Update the testcases. --no-update-testdata will give an effective speed up when you don't want to update testcases.",
    ),
    update_subtasks_data: bool | None = typer.Option(
        None, help="Update the subtasks' data."
    ),
    clear_missing_statements: bool = typer.Option(
        False,
        "--clear-missing-statements",
        help="Clear a statement field on TIOJ when the problem directory has no file for it, instead of leaving whatever TIOJ already holds there.",
    ),
):
    """
    Upload a TPS or TMT CMS batch problem directory to TIOJ. Need admin permission.

    Every part is uploaded by default. Passing --update-* uploads only the mentioned parts,
    while passing --no-update-* uploads everything but the mentioned parts. Mixing the two
    styles is an error.
    """
    update = resolve_update_options(
        {
            "metadata": update_metadata,
            "sample": update_sample,
            "checker": update_checker,
            "grader": update_grader,
            "testdata": update_testdata,
            "subtasks_data": update_subtasks_data,
        }
    )

    with closing(open_session(require_admin=True)) as tioj:
        helper.throw_status(
            f"Uploading problem {problem_id} to TIOJ with {prob_dir}..."
        )
        problem, problem_id = problem_handler.init_problem(
            prob_dir, problem_id, tioj, settings, problem_format=problem_format
        )

        testdata_first = (
            update["testdata"]
            and update["metadata"]
            and problem.metadata.get("tioj_native_text")
            and problem.metadata.get("verdict_ignore_td_list")
        )
        # TIOJ clips verdict-ignore positions to the currently uploaded testcase count.
        if testdata_first:
            problem_handler.upload_testdata(problem, problem_id, tioj, settings)

        if update["metadata"]:
            problem_handler.edit_problem(
                problem, problem_id, tioj, settings, clear_missing_statements
            )

        if update["sample"]:
            problem_handler.upload_sample(problem, problem_id, tioj, settings)

        if update["checker"] and problem.metadata["specjudge_type"] != "none":
            helper.throw_status(
                f"Detected sepcjudge_type: {problem.metadata['specjudge_type']}."
            )
            problem_handler.upload_checker(problem, problem_id, tioj, settings)

        if update["grader"] and problem.metadata["interlib_type"] != "none":
            helper.throw_status(
                f"Detected interlib_type: {problem.metadata['interlib_type']}."
            )
            problem_handler.upload_grader(problem, problem_id, tioj, settings)

        if update["testdata"] and not testdata_first:
            problem_handler.upload_testdata(problem, problem_id, tioj, settings)

        if update["subtasks_data"]:
            problem_handler.upload_subtasks_data(problem, problem_id, tioj, settings)

        helper.throw_info(
            f"Completed upload problem [bold]{problem.metadata['code']}[/bold] to TIOJ problem {problem_id}."
        )


@app.command()
def verify_problem(
    prob_dir: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=False,
        help="Path to a TPS or TMT CMS batch problem directory.",
    ),
    problem_format: ProblemFormatOption = ProblemFormat.AUTO,
):
    """
    Verify a TPS or TMT CMS batch directory before uploading to TIOJ.
    """
    require_configuration(settings)
    problem_handler.Problem(prob_dir, settings, problem_format=problem_format)


@app.command()
def update_testcase(
    prob_dir: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=False,
        help="Path to a TPS or TMT CMS batch problem directory.",
    ),
    problem_id: str = typer.Argument(
        "",
        help="The corresponding TIOJ problem id. Leave blank if you want to use 'tioj_problem_id' in problem.json.",
    ),
    problem_format: ProblemFormatOption = ProblemFormat.AUTO,
    update_file: bool = typer.Option(
        True,
        help="Whether you want to update the input and output file. You can turn on --no-update-file to speed up if you only need to update the metadata (e.g., time limit) of the testcases.",
    ),
):
    """
    Update the testcase of a problem only. Need admin permission.
    """
    with closing(open_session(require_admin=True)) as tioj:
        problem, problem_id = problem_handler.init_problem(
            prob_dir, problem_id, tioj, settings, problem_format=problem_format
        )

        problem_handler.update_testcase(
            problem, problem_id, tioj, settings, update_file
        )


@app.command()
def update_metadata(
    problem_id: str = typer.Argument(..., help="The TIOJ problem id."),
    attribute: str = typer.Argument(
        ...,
        help="The attribute name, which must be listed in 'tioj_instance.auto_parse' of the file 'tioj_instance_settings.toml' to match the corresponding attribute on TIOJ.",
    ),
    content: str = typer.Argument(
        ...,
        help="The content of the metadata. It will fail if the input is not valid for TIOJ. You can see 'metadata.schema' to learn valid inputs.",
    ),
):
    """
    Update a metadata attribute of a problem only. Need admin permission.
    """
    with closing(open_session(require_admin=True)) as tioj:
        problem_handler.update_metadata(problem_id, attribute, content, tioj, settings)


@app.command()
def update_tag(
    problem_id: str = typer.Argument(..., help="The TIOJ problem id."),
    tags: list[str] = typer.Argument(
        None,
        help="The tags to work on. A single argument may hold several of them separated by commas.",
    ),
    remove: bool = typer.Option(
        False, "--remove", "-r", help="Remove the given tags instead of adding them."
    ),
    clear: bool = typer.Option(
        False,
        "--clear",
        help="Drop the existing tags first. On its own it empties the list, together with tags it replaces them.",
    ),
    solution: bool = typer.Option(
        False,
        "--solution",
        "-s",
        help="Work on the solution tags instead of the ones shown to everyone.",
    ),
):
    """
    Update the tags of a problem. The tags already on TIOJ are kept unless --remove or --clear says otherwise. Need admin permission.
    """
    if remove and clear:
        helper.throw_error(
            "Cannot use --remove together with --clear. --clear already drops everything."
        )
    if not tags and not clear:
        helper.throw_error(
            "Give the tags to add, or --remove with the tags to drop, or --clear to empty the list."
        )
    if remove and not tags:
        helper.throw_error(
            "--remove needs the tags to drop. Use --clear to drop all of them."
        )

    with closing(open_session(require_admin=True)) as tioj:
        problem_handler.update_tag(
            problem_id,
            tags or [],
            tioj,
            settings,
            remove=remove,
            clear=clear,
            solution=solution,
        )


@app.command()
def submit(
    problem_id: str = typer.Argument(..., help="The TIOJ problem id."),
    path: str = typer.Argument(
        None, help="The path to your program source. Not needed with --list-compilers."
    ),
    compiler: str = typer.Option(
        default=None,
        help='The compiler, named the way TIOJ names it, for example "c++17" or "python3". Defaults to the one configured for the source file\'s extension. Use --list-compilers to see what the problem accepts.',
    ),
    list_compilers: bool = typer.Option(
        False,
        "--list-compilers",
        help="Print the compilers the problem accepts and exit, instead of submitting anything.",
    ),
    wait: bool = typer.Option(
        False,
        "--wait",
        help="Wait for the submission to be judged and report its verdict.",
    ),
    max_time: bool = typer.Option(
        False,
        "--max-time",
        help="With --wait, also report the largest time the submission spent on one testcase, which is the one to compare against the time limit.",
    ),
    wait_timeout: int = typer.Option(
        default=300,
        min=0,
        help="How many seconds --wait gives up after. Zero waits for as long as it takes.",
    ),
    replacement: str = typer.Option(
        default="",
        help="Replace keyword(s) to specific string(s). Doesn't support ':', ',', and whitespace in keywords or strings. Format: keyword1:string1,keyword2:string2,...",
    ),
):
    """
    Submit local program to TIOJ problem "problem_id".
    """
    if max_time and not wait:
        helper.throw_error(
            "--max-time needs --wait, since a submission that has not been judged has no times to report."
        )

    if path is None and not list_compilers:
        helper.throw_error("Missing the path to your program source.")

    with closing(open_session()) as tioj:
        replace = []
        for rep in replacement.split(","):
            rep = rep.strip().split(":")
            if len(rep) > 1:
                replace.append((rep[0], rep[1]))

        if list_compilers:
            compilers = get_compilers(problem_id, tioj, settings)
            width = max(len(name) for name, _, _ in compilers)
            for name, description, id in compilers:
                print(name.ljust(width), description.removeprefix(name + "/"))
            return

        submit_submission(
            problem_id,
            path,
            compiler,
            replace,
            tioj,
            settings,
            wait=wait,
            wait_timeout=wait_timeout,
            max_time=max_time,
        )


if __name__ == "__main__":
    app()
