class DatabaseOperationException(Exception):
    """Raised when a database operation fails."""

    def __init__(self, message: str = "Database operation failed"):
        self.message = message
        super().__init__(self.message)
