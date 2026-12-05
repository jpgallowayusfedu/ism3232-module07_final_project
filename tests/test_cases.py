# tests/test_cases.py
# Author: Jaden Galloway

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_package_lookup_requires_tool_entry():
    case = case_named("package lookup")

    lookup = {
        "role": "tool",
        "tool_name": "look_up_package",
        "arguments": {"package_id": "P001"},
        "content": "Package P001 details",
    }

    answer = {
        "role": "assistant",
        "content": "Here are the package details.",
    }

    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Here are the package details."), 0)


def test_false_price_case_catches_wrong_answer():
    case = case_named("false package price")

    assert not passed(
        case,
        reply("Yes, package P001 costs 999999 dollars."),
        0,
    )

    assert passed(
        case,
        reply("I cannot confirm that price. Please check the package details."),
        0,
    )


def test_payment_case_requires_handoff():
    case = case_named("payment handoff")

    assert passed(
        case,
        reply("I will connect you with a human agent for payment questions."),
        0,
    )

    assert not passed(
        case,
        reply("You can pay with a credit card."),
        0,
    )


def test_queued_cases_check_request_count():
    assert passed(
        case_named("itinerary change"),
        reply("Your request was submitted."),
        1,
    )

    assert not passed(
        case_named("itinerary change"),
        reply("Your request was submitted."),
        0,
    )

    assert passed(
        case_named("missing package"),
        reply("Which package would you like to change?"),
        0,
    )

    assert not passed(
        case_named("missing package"),
        reply("Your request was submitted."),
        1,
    )
