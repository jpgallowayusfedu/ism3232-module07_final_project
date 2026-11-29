# tools.py
# Austhor: Jaden Galloway

import database

class JadeToursTools:
    """Tools that allow the Jade Tours AI assistant to use its database."""

    def __init__(self, db_file):
        """Save the database file for the tools to use."""
        self.db_file = db_file