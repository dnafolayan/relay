class InvalidRefreshTokenException(Exception):
    """Raised when a refresh token is invalid."""

    def __init__(self, message: str = "Invalid refresh token"):
        self.message = message
        super().__init__(self.message)
