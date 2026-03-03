from typing import Any, Optional

from fastapi import status


class AppException(Exception):
    def __init__(self, code: int, message: str, http_status: int = status.HTTP_400_BAD_REQUEST, data: Any = None):
        self.code = code
        self.message = message
        self.http_status = http_status
        self.data = data
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, message: str = "资源不存在", data: Any = None):
        super().__init__(code=40401, message=message, http_status=status.HTTP_404_NOT_FOUND, data=data)


class ValidationException(AppException):
    def __init__(self, message: str = "参数校验失败", data: Any = None):
        super().__init__(code=40001, message=message, http_status=status.HTTP_422_UNPROCESSABLE_ENTITY, data=data)


class InternalServerException(AppException):
    def __init__(self, message: str = "服务器内部错误", data: Any = None):
        super().__init__(code=50000, message=message, http_status=status.HTTP_500_INTERNAL_SERVER_ERROR, data=data)


class BusinessException(AppException):
    def __init__(self, code: int = 40002, message: str = "业务异常", data: Optional[Any] = None):
        super().__init__(code=code, message=message, http_status=status.HTTP_400_BAD_REQUEST, data=data)

