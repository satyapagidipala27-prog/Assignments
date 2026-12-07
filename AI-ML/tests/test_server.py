
import json
import pytest

from server import (
    COURSES,
    get_training_info,
    get_course_catalog,
    list_courses,
    get_course,
    get_training_summary
)


# Resource tests
def test_training_info_resource():
    result = get_training_info()

    assert "Training Management System" in result


def test_course_catalog_resource():
    result = json.loads(get_course_catalog())

    assert len(result) == 3
    assert result[0]["name"] == "Python Programming"


# Tool tests
def test_list_courses():
    result = list_courses()

    assert result["success"] is True
    assert result["count"] == 3


def test_get_course():
    result = get_course(1)

    assert result["success"] is True
    assert result["course"]["name"] == "Python Programming"


def test_get_training_summary():
    result = get_training_summary()

    assert result["success"] is True
    assert result["total_courses"] == 3
    assert result["read_only"] is True


# Failure tests
def test_invalid_course_id():
    with pytest.raises(ValueError):
        get_course(-1)


def test_unavailable_course():
    result = get_course(999)

    assert result["success"] is False
    assert result["error"] == "Course not found."


# Logging test
def test_tool_call_logging(caplog):
    with caplog.at_level("INFO", logger="server"):
        get_course(1)

    assert "Tool called: get_course" in caplog.text


# Read-only data test
def test_course_data_is_not_modified():
    original_count = len(COURSES)

    get_course(1)
    list_courses()

    assert len(COURSES) == original_count
