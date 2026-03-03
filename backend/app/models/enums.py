from enum import Enum


class ServerApplicationStatus(str, Enum):
    """
    政务云服务器申请单状态枚举。
    预留多种状态，便于后续扩展审批/归档流程。
    """

    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    ARCHIVED = "ARCHIVED"


class OperationType(str, Enum):
    """
    操作日志类型枚举，避免在各处硬编码字符串。
    """

    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"

