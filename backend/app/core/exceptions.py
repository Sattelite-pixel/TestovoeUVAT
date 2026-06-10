from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class SppError(Exception):
    """Base domain error for SPP module."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class InactiveElementError(SppError):
    def __init__(self, spp_id: int) -> None:
        super().__init__(f"SPP element {spp_id} is inactive", status_code=400)


class ElementNotFoundError(SppError):
    def __init__(self, spp_id: int) -> None:
        super().__init__(f"SPP element {spp_id} not found in tree", status_code=400)


class CalculationNotFoundError(SppError):
    def __init__(self, calc_id: str) -> None:
        super().__init__(f"Calculation {calc_id} not found", status_code=404)


async def spp_error_handler(_: Request, exc: SppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})
