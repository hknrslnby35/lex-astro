class InputError(Exception):
    """A problem the user can fix; reported as JSON, never as a traceback."""

    def __init__(self, code, message, **extra):
        super().__init__(message)
        self.code, self.message, self.extra = code, message, extra
