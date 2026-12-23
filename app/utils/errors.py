"""Application error carrying a stable code the frontend can switch on."""


class AppError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(message)
        self.status_code, self.code, self.message = status_code, code, message


def not_found(what: str) -> AppError:
    return AppError(404, "not_found", f"{what} not found")
