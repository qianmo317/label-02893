from sqlalchemy.orm import Session

from app.models.db_models import OperationLog
from app.repositories.operation_log_repository import OperationLogRepository


class OperationLogService:
    def __init__(self, db: Session):
        self.repo = OperationLogRepository(db)

    def log(self, operation_type: str, entity_type: str, entity_id: int, operator: str | None, details: str | None) -> None:
        log = OperationLog(
            operation_type=operation_type,
            entity_type=entity_type,
            entity_id=entity_id,
            operator=operator,
            details=details,
        )
        self.repo.add_log(log)

