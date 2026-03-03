from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1 import api_router
from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging_config import setup_logging, logger
from app.core.responses import success, failure, APIResponse


def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="政务云服务器申请后端服务，提供资料模板、申请管理与智能配置生成等接口。",
    )

    register_exception_handlers(app)

    @app.get("/health", response_model=APIResponse[dict])
    def health() -> APIResponse[dict]:
        return success({"status": "ok"})

    app.include_router(api_router, prefix=settings.api_prefix)

    return app


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        logger.warning("AppException: %s", exc.message)
        return JSONResponse(
            status_code=exc.http_status,
            content=failure(exc.code, exc.message, exc.data).model_dump(),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        logger.warning("HTTPException: %s", exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content=failure(exc.status_code, str(exc.detail)).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning("RequestValidationError: %s", exc.errors())
        return JSONResponse(
            status_code=422,
            content=failure(40001, "参数校验失败", exc.errors()).model_dump(),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.error("Unhandled exception: %s", exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content=failure(50000, "服务器内部错误").model_dump(),
        )


app = create_app()

