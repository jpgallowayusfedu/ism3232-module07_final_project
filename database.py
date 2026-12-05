# database.py
# Author: Jaden Galloway

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_destinations(db_file, season, climate):
    """Find destinations that match a season and climate."""
    return query_all(
        db_file,
        "SELECT * FROM destinations WHERE best_season = ? AND climate = ?",
        (season, climate),
    )


def find_package(db_file, package_id):
    """Find one package using its exact package ID."""
    return query_one(
        db_file, "SELECT * FROM packages WHERE package_id = ?", (package_id,)
    )


def add_change_request(db_file, package_id, new_value):
    """Add a package change request and return its request number."""
    return change(
        db_file,
        "INSERT INTO change_requests (package_id, new_value, status) VALUES (?, ?, ?)",
        (package_id, new_value, "waiting"),
    )


def find_request(db_file, number):
    """Find one change request using its request number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return all change requests that are waiting for approval."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ? ORDER BY number",
        ("waiting",),
    )


def approve_request(db_file, number):
    """Approve a request and update the package itinerary."""
    request = find_request(db_file, number)

    if request is None:
        return False

    if request["status"] != "waiting":
        return False

    package = find_package(db_file, request["package_id"])

    if package is None:
        return False

    change(
        db_file,
        "UPDATE packages SET itinerary = ? WHERE package_id = ?",
        (request["new_value"], request["package_id"]),
    )

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("approved", number),
    )

    return True


def reject_request(db_file, number):
    """Reject a change request without changing the package itinerary."""
    request = find_request(db_file, number)

    if request is None:
        return False

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )

    return True


def all_packages(db_file):
    """Return all packages in the database."""
    return query_all(db_file, "SELECT * FROM packages ORDER BY package_id")


def status_report(db_file):
    """Count the number of travel packages available for each season."""
    sql = (
        "SELECT season, COUNT(*) AS package_count "
        "FROM packages "
        "GROUP BY season "
        "ORDER BY season "
    )
    return query_all(db_file, sql)


def update_package_price(db_file, package_id, price):
    """Update the price of one travel package."""
    sql = "UPDATE packages SET price = ? WHERE package_id = ?"
    change(db_file, sql, (price, package_id))


def reset_database(db_file):
    """Delete all Jade Tours tables and recreate the sample database."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS packages")
    conn.execute("DROP TABLE IF EXISTS destinations")

    conn.commit()
    conn.close()

    create_tables(db_file)
