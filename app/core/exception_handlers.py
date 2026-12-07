from fastapi import Request, status, FastAPI
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError
import logging

logger = logging.getLogger(__name__)

async def app_error_handler(
        req: Request,
        exc: AppError
) -> JSONResponse:
    logger.warning(
        "Application error: %s | Path: %s | Detail: %s",
        exc.error_code,
        req.url.path,
        exc.internal_detail or exc.detail,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": exc.error_code,
            "detail": exc.detail,
        }
    )

async def unhandled_exception_handler(
        req: Request,
        exc: Exception
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "detail": "Something went wrong. Please try again later."
        }
    )

def register_exception_handlers(app:FastAPI) -> None:
    for exc, handler in [
        (AppError, app_error_handler),
        (Exception, unhandled_exception_handler),
    ]:
        app.add_exception_handler(exc, handler)


