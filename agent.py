# agent.py
# Author: Jaden Galloway

import json
import re

HANDOFF_WORDS = [
    "payment",
    "credit card",
    "debit card",
    "card number",
]


class SupportChatbot:
    """Customer service agent for Jade Tours."""

    def __init__(self, name, instructions, tools, model):
        """Set up the chatbot with its instructions, tools, and model."""
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Process a customer message and return the assistant's response."""
        if self.needs_human(user_message):
            reply = (
                "Payment questions and payment card information must be "
                "handled by a human agent. Please contact Jade Tours "
                "staff. Do not send payment card details in this chat."
            )
            self.history.append(
                {
                    "role": "assistant",
                    "content": reply,
                }
            )
            return reply

        self.history.append(
            {
                "role": "user",
                "content": user_message,
            }
        )

        model_response = self.model.reply(
            self.instructions,
            self.history,
        )

        if model_response is None:
            reply = "Sorry, I cannot answer right now. Please try again in a moment."
        else:
            reply = self.process_model_response(model_response)

        self.history.append(
            {
                "role": "assistant",
                "content": reply,
            }
        )

        return reply

    def process_model_response(self, response):
        """Run a requested tool or return the model's regular response."""
        try:
            request = json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return response

        if not isinstance(request, dict) or "tool" not in request:
            return response

        tool_name = request.get("tool")
        arguments = request.get("arguments", {})

        if not isinstance(arguments, dict):
            return "The tool request contained invalid arguments."

        tool_result = self.tools.run(
            tool_name,
            arguments,
            self.history,
        )

        self.history.append(
            {
                "role": "tool",
                "tool_name": tool_name,
                "arguments": arguments,
                "content": tool_result,
            }
        )

        return tool_result

    def needs_human(self, text):
        """Check whether a message needs human assistance."""
        lowered = text.lower()

        return any(
            re.search(rf"\b{re.escape(word)}\b", lowered) for word in HANDOFF_WORDS
        )
