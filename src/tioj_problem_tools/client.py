import random
import re
import string
from collections.abc import Iterable, Mapping
from getpass import getpass
from typing import Any
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from html_form_to_dict import html_form_to_dict
from requests_toolbelt import MultipartEncoder

from tioj_problem_tools import helper
from tioj_problem_tools.exceptions import TIOJError

DEFAULT_REQUEST_TIMEOUT = (10.0, 120.0)  # connect and read timeouts in seconds


def gen_multipart_format(data: Mapping[str, Any]) -> MultipartEncoder:
    boundary = "----WebKitFormBoundary" + "".join(
        random.sample(string.ascii_letters + string.digits, 16)
    )
    return MultipartEncoder(fields=data, boundary=boundary)


class TIOJSession:
    """HTTP and HTML form operations for a TIOJ instance."""

    def __init__(
        self,
        tioj_url: str = "",
        login_endpoint: str = "",
        *,
        timeout: float | tuple[float, float] = DEFAULT_REQUEST_TIMEOUT,
    ) -> None:
        self.timeout = timeout
        if tioj_url == "":
            self.tioj_url = input("TIOJ url: ")
        else:
            self.tioj_url = tioj_url
        if login_endpoint == "":
            self.login_endpoint = input("Login endpoint: ")
        else:
            self.login_endpoint = login_endpoint
        self.tioj_session = requests.Session()

    def get_url(self, endpoint: str) -> str:
        return urljoin(self.tioj_url, endpoint)

    # send a get request to the endpoint
    def get(self, endpoint: str) -> requests.Response:
        try:
            response = self.tioj_session.get(
                self.get_url(endpoint), timeout=self.timeout
            )
        except requests.RequestException as exc:
            raise TIOJError(f"GET {endpoint}: {exc}") from exc
        if response.status_code >= 400:
            helper.throw_error(
                f"GET {endpoint}: Status Error with http status code {response.status_code}"
            )
        return response

    # send a post request to the endpoint with given data
    def post(
        self,
        endpoint: str,
        data: Any = None,
        files: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> requests.Response:
        try:
            response = self.tioj_session.post(
                self.get_url(endpoint),
                data=data,
                files=files,
                allow_redirects=True,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise TIOJError(f"POST {endpoint}: {exc}") from exc
        if response.status_code >= 400:
            helper.throw_error(
                f"POST {endpoint}: Status Error with http status code {response.status_code}"
            )
        return response

    # parse the index-th form with name and id in the endpoint
    def get_form(
        self,
        endpoint: str,
        index: int = 0,
        name: str | None = None,
        id: str | None = None,
    ) -> tuple[dict[str, Any], str]:
        response = self.get(endpoint)
        try:
            form = html_form_to_dict(response.content, index=index, name=name, id=id)
        except IndexError:
            helper.throw_error(f"Cannot find a form at endpoint {endpoint}")
        form_data = dict(form)
        # Rails puts a hidden unchecked value before each checkbox.
        # The submitted checkbox value takes precedence when it is checked.
        for checkbox in form.form.xpath(
            ".//input[@type='checkbox' and @checked and @name and not(@disabled)]"
        ):
            key = checkbox.attrib["name"]
            if not key.endswith("[]"):
                form_data[key] = checkbox.get("value", "on")
        for textarea in form.form.xpath(".//textarea[@name]"):
            # The browser strips one leading newline after a textarea start tag.
            form_data[textarea.attrib["name"]] = (textarea.value or "").removeprefix(
                "\n"
            )
        submit_endpoint = form.form.get("action") or endpoint
        return form_data, submit_endpoint

    # parse the index-th form with name and id in the endpoint, replace the fields from given data
    def submit_form(
        self,
        endpoint: str,
        data: Mapping[str, Any],
        deldata: Iterable[str] | None = None,
        files: Mapping[str, Any] | None = None,
        index: int = 0,
        name: str | None = None,
        id: str | None = None,
        multipart: bool = False,
    ) -> requests.Response:
        form_data, submit_endpoint = self.get_form(endpoint, index, name, id)
        form_data.update(data)
        for key in deldata or ():
            form_data.pop(key, None)
        headers = {}
        if multipart:
            m = gen_multipart_format(form_data)
            headers = {"Content-Type": m.content_type}
            form_data = m
        response = self.post(
            submit_endpoint, data=form_data, files=files, headers=headers
        )
        if response.status_code >= 400:
            helper.throw_error(
                f"Form submission {endpoint}: Status Error with http status code {response.status_code}"
            )
        return response

    # send a delete request to the endpoint, the way TIOJ's own pages do: a post carrying the
    # method as a field, alongside the authenticity token that TIOJ prints on every page
    def delete(self, endpoint: str, token_endpoint: str) -> requests.Response:
        response = self.get(token_endpoint)
        html_soup = BeautifulSoup(response.text, "html.parser")
        meta = html_soup.find("meta", {"name": "csrf-token"})
        if meta is None or not meta.get("content"):
            helper.throw_error(
                f"Cannot find an authenticity token at endpoint {token_endpoint}, maybe your TIOJ has an unexpected format?"
            )
        return self.post(
            endpoint, data={"_method": "delete", "authenticity_token": meta["content"]}
        )

    def loggedin(self) -> bool:
        """Check the current identity rather than assuming a fixed cookie count."""
        return bool(self.whoami())

    # login TIOJ
    def login(self, tioj_username: str = "", tioj_password: str = "") -> None:
        if tioj_username == "":
            tioj_username = input("TIOJ username: ")
        if tioj_password == "":
            tioj_password = getpass(f"(user: {tioj_username}) Password: ")
        helper.throw_status("Logging in...")
        data = {
            "user[username]": tioj_username,
            "user[password]": tioj_password,
            "user[remember_me]": "1",
        }
        self.submit_form(self.login_endpoint, data)
        if not self.loggedin():
            helper.throw_error("Oh No! Invalid login or password.")
        helper.throw_info("Login successful!")

    def whoami(self) -> str:
        """Read the authenticated user's name from the navigation menu.

        TIOJ renders the user profile immediately before its Sign out link.
        A public page may contain other user links, so do not accept those as
        evidence that this session is authenticated.
        """
        if not self.tioj_session.cookies:
            return ""
        response = self.get("/")
        soup = BeautifulSoup(response.text, "html.parser")
        for link in soup.find_all("a", href=True):
            if link.get_text(strip=True) != "Sign out":
                continue
            item = link.find_parent("li")
            profile_item = item.find_previous_sibling("li") if item else None
            profile = profile_item.find("a", href=True) if profile_item else None
            if profile and re.match(r"^/users/[^/]+/?$", profile["href"]):
                return profile.get_text(strip=True)
            helper.throw_error(
                "Cannot find the user page next to Sign out, maybe your TIOJ has an unexpected format?"
            )
        return ""

    # check whehter current session has admin permission
    def isadmin(self) -> bool:
        username = self.whoami()
        if not username:
            return False
        # New TIOJ
        response = self.get(f"/users/{username}")
        html_soup = BeautifulSoup(response.text, "html.parser")
        td_array = html_soup.find_all("td")
        for i, tag in enumerate(td_array):
            if (
                tag.string == "Admin:"
                and i + 1 < len(td_array)
                and td_array[i + 1].string == "true"
            ):
                return True
        # Old TIOJ
        response = self.get("/")
        html_soup = BeautifulSoup(response.text, "html.parser")
        links = html_soup.find_all("a", href=True)
        for link in links:
            if link["href"] == "/edit_announcement":
                return True
        return False

    def close(self) -> None:
        """Close the underlying HTTP session."""
        self.tioj_session.close()


# Keep the previous import available while callers migrate to the new name.
TIOJ_Session = TIOJSession
