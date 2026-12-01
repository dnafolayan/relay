class RefreshSessionRevokedException(Exception):
    """Raised when a refresh session has been revoked."""

    def __init__(self, message: str = "Refresh session revoked"):
        self.message = message
        super().__init__(self.message)
