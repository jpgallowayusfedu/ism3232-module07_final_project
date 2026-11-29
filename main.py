# main.py
# Author: Jaden Galloway

import database
from agent import SupportChatbot
from keyword_model import KeywordModel
from settings import DB_FILE, INSTRUCTIONS
from tools import JadeToursTools


def customer_chat(agent):
    """Allow the customer to chat with Jade Tours."""
    print("\nWelcome to Jade Tours!")
    print("Type a message, or type quit to stop.\n")

    while True:
        message = input("You: ").strip()

        if message.lower() == "quit":
            print("\nThank you for choosing Jade Tours!")
            break

        if not message:
            continue

        response = agent.respond(message)
        print(f"\nJade: {response}\n")


def staff_review(db_file):
    """Allow staff to approve or reject waiting change requests."""
    requests = database.waiting_requests(db_file)

    print("\n========== STAFF REVIEW ==========")

    if not requests:
        print("There are no waiting change requests.")
        return

    for request in requests:
        print(f"\nRequest {request['number']}: {request['package_id']}")
        print(f"Requested change: {request['new_value']}")

        decision = input("Approve? yes or no: ").strip().lower()

        if decision in ("yes", "y"):
            approved = database.approve_request(
                db_file,
                request["number"],
            )

            if approved:
                print("Request approved.")

                package = database.find_package(
                    db_file,
                    request["package_id"],
                )

                if package:
                    print("\nUpdated package information:")
                    print(f"Package: {package['package_name']}")
                    print(f"Destination: {package['destination']}")
                    print(f"Itinerary: {package['itinerary']}")
            else:
                print("The request could not be approved.")

        elif decision in ("no", "n"):
            rejected = database.reject_request(
                db_file,
                request["number"],
            )

            if rejected:
                print("Request rejected. The package was not changed.")
            else:
                print("The request could not be rejected.")

        else:
            print("Invalid response. The request remains waiting.")


def main():
    """Start Jade Tours and handle customer and staff interactions."""
    database.create_tables(DB_FILE)

    tools = JadeToursTools(DB_FILE)
    model = KeywordModel()

    agent = SupportChatbot(
        "Jade",
        INSTRUCTIONS,
        tools,
        model,
    )

    customer_chat(agent)
    staff_review(DB_FILE)


if __name__ == "__main__":
    main()
