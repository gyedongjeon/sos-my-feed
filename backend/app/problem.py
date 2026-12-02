"""A request the app cannot carry out, however the request was made."""


class Problem(Exception):
    """Carries the HTTP status and the message the page shows."""

    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail
