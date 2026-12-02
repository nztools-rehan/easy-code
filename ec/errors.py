class ECError(Exception):
    """Kesalahan yang ramah pemula / A beginner-friendly error."""

    def __init__(self, message, line=None, file=None, hint=None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.file = file
        self.hint = hint
