class SchoolNotFoundException(Exception):
    """Raised when a school cannot be found."""

    def __init__(
        self,
        school_id: int | None = None,
        message: str | None = None,
    ):
        self.school_id = school_id
        self.message = message or (
            f"School with ID {school_id} not found"
            if school_id is not None
            else "School not found"
        )
        super().__init__(self.message)
