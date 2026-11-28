from __future__ import annotations

from bs4 import BeautifulSoup
from dynaconf import Dynaconf

from tioj_problem_tools.client import TIOJSession


def get_data_idmap(
    problem_id: str, tioj: TIOJSession, settings: Dynaconf
) -> dict[str, list[str]]:
    """Parse a TIOJ problem's testcase list. Collect all the id for each testcase
    (use the file name for identification).

    Returns: A dictionary with the testcase file name as key, the id string
    array as value.

    Requires admin permission.
    """
    page = tioj.get(settings.endpoints.testdata_list % problem_id)
    soup = BeautifulSoup(page.text, "html.parser")
    trs = soup.find_all("tr")

    data_idmap = dict()
    for i in range(1, len(trs)):
        tds = trs[i].find_all("td")
        name = tds[1].text.split(".")[0]
        if name in data_idmap:
            data_idmap[name].append(tds[0].text)
        else:
            data_idmap[name] = [tds[0].text]

    return data_idmap
