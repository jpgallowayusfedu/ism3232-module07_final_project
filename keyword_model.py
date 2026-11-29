# keyword_model.py
# Author: Jaden Galloway

import json
import re


class KeywordModel:
    """A simple keyword-based model for Jade Tours."""

    def reply(self, instructions, history):
        """Choose a tool based on keywords in the customer's latest message."""
        if not history:
            return "How can I help you plan your trip?"

        message = history[-1]["content"]
        text = message.lower()

        package_match = re.search(r"\bP\d+\b", message, re.IGNORECASE)

        if any(
            word in text for word in ["destination", "climate", "season", "weather"]
        ):
            seasons = [
                "spring",
                "summer",
                "fall",
                "autumn",
                "winter",
            ]

            climates = [
                "tropical",
                "temperate",
                "mediterranean",
                "subtropical",
                "oceanic",
                "dry",
                "humid",
            ]

            season = next((word for word in seasons if word in text), None)
            climate = next((word for word in climates if word in text), None)

            if season and climate:
                return json.dumps(
                    {
                        "tool": "find_destinations",
                        "arguments": {
                            "season": season.title(),
                            "climate": climate.title(),
                        },
                    }
                )

            return (
                "Please tell me which season and climate you prefer. "
                "For example, winter and tropical."
            )

        if any(
            word in text
            for word in ["status", "approval", "approved", "rejected", "check request"]
        ):
            number_match = re.search(
                r"\b(?:request\s*)?#?(\d+)\b",
                message,
                re.IGNORECASE,
            )

            if number_match:
                return json.dumps(
                    {
                        "tool": "check_request",
                        "arguments": {
                            "number": number_match.group(1),
                        },
                    }
                )

            return "Please provide your change request number."

        if any(
            word in text
            for word in ["change", "modify", "update", "add", "include", "remove"]
        ):
            if not package_match:
                return "Please provide the package ID you want to change."

            change_match = re.search(
                r"\b(?:change|modify|update|add|include|remove|replace)\b.*",
                message,
                re.IGNORECASE,
            )

            if not change_match:
                return "Please describe the change you would like to request."

            new_value = change_match.group(0).strip()

            return json.dumps(
                {
                    "tool": "request_package_change",
                    "arguments": {
                        "package_id": package_match.group(0).upper(),
                        "new_value": new_value,
                    },
                }
            )

        if package_match or "package" in text or "itinerary" in text:
            if not package_match:
                return "Please provide a package ID, such as P001."

            return json.dumps(
                {
                    "tool": "look_up_package",
                    "arguments": {
                        "package_id": package_match.group(0).upper(),
                    },
                }
            )

        return (
            "Welcome to Jade Tours! I can help you find destinations, "
            "look up packages, request itinerary changes, and check "
            "change request status."
        )
