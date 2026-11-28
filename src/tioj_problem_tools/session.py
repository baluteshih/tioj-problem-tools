import tioj_problem_tools.helper as helper
from tioj_problem_tools.client import TIOJSession
from tioj_problem_tools.config import require_configuration, settings


def open_session(require_admin: bool = False) -> TIOJSession:
    """Open a logged in TIOJ session from the configured credentials. Every command
    that talks to TIOJ goes through here, so that resolving the credentials
    stays in one place.

    Raises TIOJError when admin permission is required but the account lacks it.
    """
    require_configuration(settings)
    tioj = TIOJSession(settings.default.tioj_url, settings.endpoints.login)
    try:
        tioj.login(settings.default.tioj_username, settings.default.tioj_password)

        if require_admin and not tioj.isadmin():
            helper.throw_error(
                f"The user [bold]{tioj.whoami()}[/bold] doesn't have admin permission!"
            )

    except BaseException:
        tioj.close()
        raise

    return tioj
