"""Expected failures that can be reported by the command-line interface."""


class TIOJError(Exception):
    """An operation could not be completed, with a corresponding CLI exit code."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code
