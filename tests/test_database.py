
import sqlite3

from database import (
    create_tables,
    find_destinations,
    find_package,
    add_change_request,
    find_request,
    waiting_requests,
    approve_request,
    reject_request,
    all_packages,
)

def make_db(tmp_path):
    """Create a fresh test database."""
    db_file = tmp_path / "jade_tours.db"
    create_tables(db_file)
    return db_file

def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)

    create_tables(db_file)

    packages = all_packages(db_file)

    conn = sqlite3.connect(db_file)
    destination_count = conn.execute(
        "SELECT COUNT(*) FROM destinations"
    ).fetchone()[0]
    conn.close()

    assert len(packages) == 5
    assert destination_count == 5

def test_find_destinations_matches_season_and_climate(tmp_path):
    db_file = make_db(tmp_path)

    conn = sqlite3.connect(db_file)
    destination = conn.execute(
        "SELECT best_season, climate FROM destinations LIMIT 1"
    ).fetchone()
    conn.close()

    results = find_destinations(db_file, destination[0], destination[1])

    assert len(results) >= 1
    assert all(item["best_season"] == destination[0] for item in results)
    assert all(item["climate"] == destination[1] for item in results)

def test_find_package_uses_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    package = find_package(db_file, "P001")

    assert package is not None
    assert package["package_id"] == "P001"

    assert find_package(db_file, "P999") is None

def test_add_change_request_creates_waiting_request(tmp_path):
    db_file = make_db(tmp_path)

    number = add_change_request(
        db_file,
        "P001",
        "Add a visit to a local market."
    )

    request = find_request(db_file, number)

    assert request is not None
    assert request["package_id"] == "P001"
    assert request["new_value"] == "Add a visit to a local market."
    assert request["status"] == "waiting"

def test_waiting_requests_returns_only_waiting_requests(tmp_path):
    db_file = make_db(tmp_path)

    first = add_change_request(db_file, "P001", "Add a beach day.")
    second = add_change_request(db_file, "P001", "Add a museum visit.")

    waiting = waiting_requests(db_file)

    assert len(waiting) == 2
    assert [request["number"] for request in waiting] == [first, second]

def test_approve_request_updates_itinerary(tmp_path):
    db_file = make_db(tmp_path)

    original_package = find_package(db_file, "P001")
    number = add_change_request(
        db_file,
        "P001",
        "Add a visit to a local market."
    )

    result = approve_request(db_file, number)

    updated_package = find_package(db_file, "P001")
    updated_request = find_request(db_file, number)

    assert result is True
    assert updated_package["itinerary"] == "Add a visit to a local market."
    assert updated_package["itinerary"] != original_package["itinerary"]
    assert updated_request["status"] == "approved"

def test_reject_request_does_not_change_itinerary(tmp_path):
    db_file = make_db(tmp_path)

    original_package = find_package(db_file, "P001")
    number = add_change_request(
        db_file,
        "P001",
        "Add a visit to a local market."
    )

    result = reject_request(db_file, number)

    updated_package = find_package(db_file, "P001")
    updated_request = find_request(db_file, number)

    assert result is True
    assert updated_package["itinerary"] == original_package["itinerary"]
    assert updated_request["status"] == "rejected"

def test_all_packages_returns_package_dictionaries(tmp_path):
    db_file = make_db(tmp_path)

    packages = all_packages(db_file)

    assert len(packages) == 5
    assert all(isinstance(package, dict) for package in packages)
    assert packages[0]["package_id"] == "P001"