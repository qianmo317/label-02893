from typing import Generic, Optional, TypeVar

from pydantic import BaseModel


T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    code: int
    message: str
    data: Optional[T] = None


def success(data: Optional[T] = None, message: str = "成功") -> APIResponse[T]:
    return APIResponse(code=0, message=message, data=data)


def failure(code: int, message: str, data: Optional[T] = None) -> APIResponse[T]:
    return APIResponse(code=code, message=message, data=data)

