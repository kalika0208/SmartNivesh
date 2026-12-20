class AppError(Exception):
    """A problem we want to show to the user (bad input, wrong password, LLM down...)."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
