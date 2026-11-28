import pytest

from tioj_problem_tools.helper import compress_id_list
from tioj_problem_tools.tps_parser import (
    DataParseError,
    MappingVisitor,
    parse_data_or_throw,
)


@pytest.mark.parametrize(
    "kind,expected",
    [
        (
            "Batch",
            {
                "shared": {"shared-01"},
                "samples": {"0-01", "shared-01"},
                "full": {"0-01", "shared-01", "1-01"},
            },
        ),
        (
            "OutputOnly",
            {"shared": {"01"}, "samples": {"01", "02"}, "full": {"01", "02", "03"}},
        ),
    ],
)
def test_mapping_and_test_names(kind, expected):
    visitor = MappingVisitor()
    parse_data_or_throw(
        [
            "# comment",
            "",
            "@testset shared",
            "gen 0",
            "@subtask samples",
            "@include shared",
            "gen 1",
            "@subtask full",
            "@include samples shared",
            "gen 2",
        ],
        {"type": kind},
        visitor,
    )
    assert visitor.tests_map == expected
    assert visitor.subtasks == ["samples", "full"]


@pytest.mark.parametrize(
    "lines,line,message",
    [
        (["gen 0"], 1, "No subtask"),
        (["@subtask a", "@include missing"], 2, "Undefined testset"),
        (["# comment", "@unknown"], 2, "Unknown command"),
    ],
)
def test_parser_errors(lines, line, message):
    with pytest.raises(DataParseError, match=message) as exc:
        parse_data_or_throw(lines, {"type": "Batch"}, MappingVisitor())
    assert exc.value.line_number == line


@pytest.mark.parametrize(
    "ids,expected",
    [
        ([], ""),
        (["5", "2", "3", "2", "1"], "1-3,5"),
        (["7"], "7"),
        (["abc", "2"], "abc,2"),
    ],
)
def test_compress_testdata_ids(ids, expected):
    assert compress_id_list(ids) == expected
