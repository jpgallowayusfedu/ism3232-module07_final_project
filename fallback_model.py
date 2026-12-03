# fallback_model.py
# Author: Jaden Galloway


class FallbackModel:
    """Use a primary model and fall back to keyword rules if needed."""

    def __init__(self, primary_model, fallback_model):
        self.primary_model = primary_model
        self.fallback_model = fallback_model

    def reply(self, instructions, history):
        """Try the primary model before using the fallback."""
        response = self.primary_model.reply(instructions, history)

        if response is not None:
            return response

        return self.fallback_model.reply(instructions, history)
