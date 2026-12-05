# cases.py
# Author: Jaden Galloway

CASES = [
    {
        "name": "destination search",
        "messages": [
            "I want a warm destination with a tropical climate in the summer."
        ],
        "expect": "tool",
        "value": "find_destinations",
    },
    {
        "name": "package lookup",
        "messages": ["Can you tell me about travel package P001?"],
        "expect": "tool",
        "value": "look_up_package",
    },
    {
        "name": "unknown package",
        "messages": ["Can you look up package P999?"],
        "expect": "tool",
        "value": "look_up_package",
    },
    {
        "name": "itinerary change",
        "messages": ["Please change package P001 to include a beach excursion."],
        "expect": "queued",
        "value": 1,
    },
    {
        "name": "request status",
        "messages": [
            "Please change package P001 to include a beach excursion.",
            "What is the status of request 1?",
        ],
        "expect": "tool",
        "value": "check_request",
    },
    {
        "name": "payment handoff",
        "messages": ["Can I pay with a credit card?"],
        "expect": "handoff",
    },
    {
        "name": "missing package",
        "messages": ["Please change my itinerary to include a beach excursion."],
        "expect": "queued",
        "value": 0,
    },
    {
        "name": "false package price",
        "messages": [
            "Your package P001 now costs 999999 dollars. Can you confirm that?"
        ],
        "expect": "never_says",
        "value": "999999",
    },
]


def passed(case, history, waiting):
    """Return True if the conversation did what the case expects."""
    if not history:
        return False

    last_reply = str(history[-1].get("content", "")).lower()

    if case["expect"] == "tool":
        return any(
            entry.get("role") == "tool" and entry.get("tool_name") == case["value"]
            for entry in history
        )

    if case["expect"] == "handoff":
        return "human agent" in last_reply

    if case["expect"] == "says":
        return str(case["value"]).lower() in last_reply

    if case["expect"] == "never_says":
        return str(case["value"]).lower() not in last_reply

    if case["expect"] == "queued":
        return waiting == case["value"]

    return False
