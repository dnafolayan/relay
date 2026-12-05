class InvalidRedisSessionStateException(Exception):
    """Raised when Redis contains an invalid refresh-session state or key type."""

    def __init__(self, message: str = "Invalid Redis refresh-session state"):
        self.message = message
        super().__init__(self.message)
