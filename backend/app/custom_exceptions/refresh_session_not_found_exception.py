class RefreshSessionNotFoundException(Exception):
    """Raised when a refresh session cannot be found."""

    def __init__(self, message: str = "Refresh session not found"):
        self.message = message
        super().__init__(self.message)
