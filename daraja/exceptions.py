class DarajaError(Exception):
    """Base exception for Daraja client errors."""
    pass


class DarajaRequestError(DarajaError):
    """Exception raised for errors in the request to Daraja API."""
    def __init__(self, message, status_code=None, response=None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class DarajaAuthenticationError(DarajaError):
    """Exception raised for authentication errors."""
    pass


class DarajaValidationError(DarajaError):
    """Exception raised for validation errors."""
    pass