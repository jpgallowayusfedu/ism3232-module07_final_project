# tests/test_tools.py
# Author: Jaden Galloway

import database
from tools import JadeToursTools


def make_db(tmp_path):
    """Create a temporary database for testing."""
    db_file = tmp_path / "test_jade_tours.db"
    database.create_tables(db_file)
    return db_file


def test_find_destinations_from_customer_message(tmp_path):
    """The destination tool finds destinations matching the customer's request."""
    db_file = make_db(tmp_path)

    database.change(
        db_file,
        """
        INSERT INTO destinations
        (destination_id, name, country, climate, best_season, average_budget)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("TEST01", "Test Island", "Test Country", "Tropical", "Summer", 1500.0),
    )

    tools = JadeToursTools(db_file)

    history = [
        {
            "role": "user",
            "content": "I want to travel in Summer somewhere with a Tropical climate.",
        }
    ]

    result = tools.run(
        "find_destinations",
        {"season": "Summer", "climate": "Tropical"},
        history,
    )

    assert "Test Island" in result
    assert "Test Country" in result


def test_look_up_package_p001(tmp_path):
    """The package lookup tool retrieves package P001."""
    db_file = make_db(tmp_path)
    tools = JadeToursTools(db_file)

    history = [{"role": "user", "content": "Can you look up package P001?"}]

    result = tools.run(
        "look_up_package",
        {"package_id": "P001"},
        history,
    )

    assert "Package ID: P001" in result


def test_request_package_change_is_waiting(tmp_path):
    """A package change request is filed with waiting status."""
    db_file = make_db(tmp_path)
    tools = JadeToursTools(db_file)

    history = [
        {
            "role": "user",
            "content": "For package P001, please add a beach excursion.",
        }
    ]

    result = tools.run(
        "request_package_change",
        {
            "package_id": "P001",
            "new_value": "add a beach excursion",
        },
        history,
    )

    requests = database.waiting_requests(db_file)

    assert "waiting for staff approval" in result
    assert "has not been changed yet" in result
    assert len(requests) == 1
    assert requests[0]["package_id"] == "P001"
    assert requests[0]["new_value"] == "add a beach excursion"
    assert requests[0]["status"] == "waiting"


def test_unknown_tool_is_refused(tmp_path):
    """The run method refuses a tool that does not exist."""
    db_file = make_db(tmp_path)
    tools = JadeToursTools(db_file)

    result = tools.run("delete_package", {}, [])

    assert "There is no tool named delete_package." == result


def test_missing_package_id_is_refused(tmp_path):
    """The tool refuses a package lookup when the ID is missing."""
    db_file = make_db(tmp_path)
    tools = JadeToursTools(db_file)

    result = tools.run(
        "look_up_package",
        {},
        [{"role": "user", "content": "Can you look up a package?"}],
    )

    assert "package ID is missing" in result


def test_package_id_not_provided_by_customer_is_refused(tmp_path):
    """The tool refuses an ID that the customer never supplied."""
    db_file = make_db(tmp_path)
    tools = JadeToursTools(db_file)

    history = [{"role": "user", "content": "Can you recommend a travel package?"}]

    result = tools.run(
        "look_up_package",
        {"package_id": "P001"},
        history,
    )

    assert "has not provided that package ID" in result


def test_p0010_does_not_count_as_p001(tmp_path):
    """P0010 must not be accepted as the customer providing P001."""
    db_file = make_db(tmp_path)
    tools = JadeToursTools(db_file)

    history = [{"role": "user", "content": "Can you look up package P0010?"}]

    result = tools.run(
        "look_up_package",
        {"package_id": "P001"},
        history,
    )

    assert "has not provided that package ID" in result
