# ollama_model.py
# Author: Jaden Galloway

from ollama import ResponseError, chat

MAX_MESSAGES = 20


class OllamaModel:
    """Connect Jade Tours to a local Ollama model."""

    def __init__(self, model_name):
        self.model_name = model_name

    def reply(self, instructions, history):
        """Send instructions and recent conversation history to Ollama."""
        messages = [{"role": "system", "content": instructions}] + list(
            history[-MAX_MESSAGES:]
        )

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
            )
        except ConnectionError:
            return None
        except ResponseError:
            return None

        return response.message.content
