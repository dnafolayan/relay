class InvalidSessionDataException(Exception):
    def __init__(
        self, message: str = "user_id and or school_id are missing from session data"
    ):
        self.message = message
        super().__init__(self.message)
