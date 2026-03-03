from sqlalchemy.orm import Session

from app.models.db_models import OperationLog


class OperationLogRepository:
    def __init__(self, db: Session):
        self.db = db

    def add_log(self, log: OperationLog) -> None:
        self.db.add(log)
        self.db.commit()

