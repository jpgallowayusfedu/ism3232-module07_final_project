# tests/test_agent.py
# Author: Jaden Galloway

import database
from agent import SupportChatbot
from tools import JadeToursTools


class FakeModel:
    """A predictable model used for testing the agent."""

    def __init__(self, response):
        self.response = response

    def reply(self, instructions, history):
        """Return the prepared response."""
        return self.response


def make_db(tmp_path):
    """Create a temporary Jade Tours database."""
    db_file = tmp_path / "test_jade_tours.db"
    database.create_tables(db_file)
    return db_file


def test_agent_looks_up_package_p001(tmp_path):
    """The agent retrieves package information through its tool."""
    db_file = make_db(tmp_path)

    tools = JadeToursTools(db_file)

    model = FakeModel(
        '{"tool": "look_up_package", "arguments": {"package_id": "P001"}}'
    )

    agent = SupportChatbot(
        "Jade",
        "You are Jade Tours assistant.",
        tools,
        model,
    )

    result = agent.respond("Can you look up package P001?")

    assert "Package ID: P001" in result


def test_agent_refuses_package_id_customer_never_provided(tmp_path):
    """The agent refuses a change using a package ID the customer never gave."""
    db_file = make_db(tmp_path)

    tools = JadeToursTools(db_file)

    model = FakeModel(
        '{"tool": "request_package_change", '
        '"arguments": {'
        '"package_id": "P001", '
        '"new_value": "add a beach excursion"'
        "}}"
    )

    agent = SupportChatbot(
        "Jade",
        "You are Jade Tours assistant.",
        tools,
        model,
    )

    result = agent.respond("I would like to add a beach excursion to my trip.")

    requests = database.waiting_requests(db_file)

    assert "has not provided that package ID" in result
    assert len(requests) == 0
