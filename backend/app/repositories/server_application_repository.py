from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.db_models import ServerApplication


class ServerApplicationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, entity: ServerApplication) -> ServerApplication:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def get(self, entity_id: int) -> Optional[ServerApplication]:
        return self.db.get(ServerApplication, entity_id)

    def delete(self, entity: ServerApplication) -> None:
        self.db.delete(entity)
        self.db.commit()

    def list_paginated(self, page: int, size: int) -> Tuple[List[ServerApplication], int]:
        stmt = select(ServerApplication).order_by(ServerApplication.created_at.desc())
        total = self.db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
        items = self.db.execute(stmt.offset((page - 1) * size).limit(size)).scalars().all()
        return items, total

    def save(self, entity: ServerApplication) -> ServerApplication:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

