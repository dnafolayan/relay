class SchoolAlreadyExistsException(Exception):
    def __init__(self, email: str, message: str):
        self.email = email
        self.message = f"School email '{self.email}' is already registered: {message}"
        super().__init__(self.message)
