# tools.py
# Author: Jaden Galloway

import re

import database


class JadeToursTools:
    """Tools that allow the Jade Tours AI assistant to use its database."""

    def __init__(self, db_file):
        """Save the database file for the tools to use."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the AI assistant is allowed to use."""
        return [
            self.find_destinations,
            self.look_up_package,
            self.request_package_change,
            self.check_request,
        ]

    def find_destinations(self, season, climate):
        """Find destinations that match the requested season and climate.

        Args:
            season: The best season to visit.
            climate: The desired climate.
        """
        destinations = database.find_destinations(self.db_file, season, climate)

        if not destinations:
            return "No destinations matched that season and climate."

        results = []
        for destination in destinations:
            results.append(
                f"{destination['name']} in {destination['country']} "
                f"has a {destination['climate']} climate and is best "
                f"visited during {destination['best_season']}."
            )

        return "\n".join(results)

    def look_up_package(self, package_id):
        """Retrieve a travel package using its exact package ID.

        Args:
            package_id: The ID of the package to retrieve.
        """
        package = database.find_package(self.db_file, package_id)

        if package is None:
            return f"No package was found with ID {package_id}."

        return (
            f"Package ID: {package['package_id']}\n"
            f"Destination: {package['destination']}\n"
            f"Package name: {package['package_name']}\n"
            f"Duration: {package['duration_days']} days\n"
            f"Price: ${package['price']:.2f}\n"
            f"Itinerary: {package['itinerary']}\n"
            f"Season: {package['season']}"
        )

    def request_package_change(self, package_id, new_value):
        """Submit a request to modify an existing travel package.

        Args:
            package_id: The ID of the package to modify.
            new_value: The requested new itinerary or package value.
        """
        package = database.find_package(self.db_file, package_id)

        if package is None:
            return f"No package was found with ID {package_id}."

        number = database.add_change_request(self.db_file, package_id, new_value)

        return (
            f"Your change request #{number} for package {package_id} "
            "has been submitted. It is waiting for staff approval. "
            "The package has not been changed yet."
        )

    def check_request(self, number):
        """Check the current status of a package change request.

        Args:
            number: The change request number to look up.
        """
        request = database.find_request(self.db_file, number)

        if request is None:
            return f"No change request was found with number {number}."

        status = request["status"]

        if status == "waiting":
            message = "Your request is still waiting for staff approval."
        elif status == "approved":
            message = "Your request has been approved."
        elif status == "rejected":
            message = "Your request has been rejected."
        else:
            message = f"Your request has an unknown status: {status}."

        return (
            f"Request #{request['number']} for package "
            f"{request['package_id']}: {message}"
        )

    def run(self, name, arguments, history):
        """Check a tool request before allowing it to run."""

        if name == "find_destinations":
            season = self.clean(arguments, "season")
            climate = self.clean(arguments, "climate")

            if season == "" or climate == "":
                return "The season and climate are both required."

            return self.find_destinations(season, climate)

        if name == "look_up_package":
            package_id = self.clean(arguments, "package_id")

            if package_id == "":
                return "The package ID is missing. Ask the customer for it."

            if not self.valid_package_id(package_id):
                return "Invalid package ID. Please provide a valid package ID."

            if not self.customer_said(history, package_id):
                return "The customer has not provided that package ID. Ask them for it."

            return self.look_up_package(package_id)

        if name == "request_package_change":
            package_id = self.clean(arguments, "package_id")
            new_value = self.clean(arguments, "new_value")

            if package_id == "" or new_value == "":
                return "The package ID and requested change are both needed."

            if not self.valid_package_id(package_id):
                return "Invalid package ID. Please provide a valid package ID."

            if not self.customer_said(history, package_id):
                return "The customer has not provided that package ID. Ask them for it."

            if not self.customer_said(history, new_value):
                return (
                    "The customer has not provided that requested change. "
                    "Ask them to describe the change."
                )

            return self.request_package_change(package_id, new_value)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing. Ask the customer for it."

            if not self.customer_said(history, number):
                return (
                    "The customer has not provided that request number. "
                    "Ask them for it."
                )

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return an argument as text without extra spaces."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return the individual whole words in a piece of text."""
        return re.findall(r"\b[\w-]+\b", text.lower())

    def customer_said(self, history, text):
        """Check whether the customer provided the exact words."""
        requested_words = self.words(text)

        if not requested_words:
            return False

        for message in history:
            if message["role"] == "user":
                customer_words = self.words(message["content"])

                for index in range(len(customer_words) - len(requested_words) + 1):
                    if (
                        customer_words[index : index + len(requested_words)]
                        == requested_words
                    ):
                        return True

        return False

    def valid_package_id(self, package_id):
        """Check whether a package ID follows the expected format."""
        return re.fullmatch(r"P\d{3}", package_id) is not None
