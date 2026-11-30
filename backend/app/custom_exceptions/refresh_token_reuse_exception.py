class RefreshTokenReuseException(Exception):
    """Raised when a refresh token reuse attempt is detected."""

    def __init__(self, message: str = "Refresh token reuse detected"):
        self.message = message
        super().__init__(self.message)
