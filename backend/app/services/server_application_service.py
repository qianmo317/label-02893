from typing import List, Tuple

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.core.logging_config import logger
from app.models.db_models import ServerApplication
from app.models.enums import OperationType, ServerApplicationStatus
from app.models.schemas import (
    ServerApplicationCreate,
    ServerApplicationUpdate,
    ServerPlan,
)
from app.repositories.server_application_repository import ServerApplicationRepository
from app.services.llm_service import BaseLLMService
from app.services.operation_log_service import OperationLogService


class ServerApplicationService:
    """
    政务云服务器申请单领域服务。

    负责封装业务规则（状态流转、配置生成等），避免在 Controller 层堆积业务逻辑。
    """

    def __init__(self, db: Session, llm_service: BaseLLMService):
        self.db = db
        self.repo = ServerApplicationRepository(db)
        self.llm_service = llm_service
        self.op_log_service = OperationLogService(db)

    def create(self, payload: ServerApplicationCreate, operator: str | None = None) -> ServerApplication:
        """
        创建申请单，并根据需要生成服务器配置方案。
        """
        entity = ServerApplication(
            applicant_name=payload.applicant_name,
            department=payload.department,
            contact_email=str(payload.contact_email),
            contact_phone=payload.contact_phone,
            project_name=payload.project_name,
            project_description=payload.project_description,
            data_level=payload.data_level,
            availability_requirement=payload.availability_requirement,
            concurrency_estimate=payload.concurrency_estimate,
            data_volume_estimate_gb=payload.data_volume_estimate_gb,
            external_network_needed=payload.external_network_needed,
            external_audience_desc=payload.external_audience_desc,
            database_type_preference=payload.database_type_preference,
            status=ServerApplicationStatus.DRAFT.value,
        )

        if payload.auto_generate_plan:
            logger.info("开始基于资料生成服务器配置方案")
            plan = self.llm_service.generate_plan(payload)
            entity.generated_plan = plan.model_dump()

        entity = self.repo.create(entity)
        logger.info("创建政务云服务器申请单 success, id=%s", entity.id)
        self.op_log_service.log(
            operation_type=OperationType.CREATE.value,
            entity_type="ServerApplication",
            entity_id=entity.id,
            operator=operator,
            details=f"创建申请单 {entity.project_name}",
        )
        return entity

    def get(self, entity_id: int) -> ServerApplication:
        """
        根据主键获取申请单，不存在则抛出业务异常。
        """
        entity = self.repo.get(entity_id)
        if not entity:
            raise NotFoundException("申请单不存在")
        return entity

    def delete(self, entity_id: int, operator: str | None = None) -> None:
        """
        删除申请单。

        如后续需要支持逻辑删除或状态校验，可在此集中扩展，而无需改动 Controller。
        """
        entity = self.get(entity_id)
        self.repo.delete(entity)
        logger.info("删除政务云服务器申请单 success, id=%s", entity_id)
        self.op_log_service.log(
            operation_type=OperationType.DELETE.value,
            entity_type="ServerApplication",
            entity_id=entity_id,
            operator=operator,
            details=f"删除申请单 {entity.project_name}",
        )

    def list_paginated(self, page: int, size: int) -> Tuple[List[ServerApplication], int]:
        """
        分页查询申请单列表。
        """
        return self.repo.list_paginated(page, size)

    def regenerate_plan(self, entity_id: int) -> ServerApplication:
        """
        基于当前申请单资料重新生成服务器配置方案。
        """
        entity = self.get(entity_id)

        payload = ServerApplicationCreate(
            applicant_name=entity.applicant_name,
            department=entity.department,
            contact_email=entity.contact_email,
            contact_phone=entity.contact_phone,
            project_name=entity.project_name,
            project_description=entity.project_description,
            data_level=entity.data_level,
            availability_requirement=entity.availability_requirement,
            concurrency_estimate=entity.concurrency_estimate,
            data_volume_estimate_gb=entity.data_volume_estimate_gb,
            external_network_needed=entity.external_network_needed,
            external_audience_desc=entity.external_audience_desc,
            database_type_preference=entity.database_type_preference,
            auto_generate_plan=True,
        )

        logger.info("重新基于资料生成服务器配置方案, id=%s", entity_id)
        plan: ServerPlan = self.llm_service.generate_plan(payload)
        entity.generated_plan = plan.model_dump()
        entity = self.repo.save(entity)

        self.op_log_service.log(
            operation_type=OperationType.UPDATE.value,
            entity_type="ServerApplication",
            entity_id=entity.id,
            operator=None,
            details="重新生成服务器配置方案",
        )
        return entity

    def update(self, entity_id: int, payload: ServerApplicationUpdate, operator: str | None = None) -> ServerApplication:
        """
        更新申请单基础资料。
        """
        entity = self.get(entity_id)

        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(entity, field, value)

        entity = self.repo.save(entity)
        logger.info("更新政务云服务器申请单 success, id=%s", entity_id)
        self.op_log_service.log(
            operation_type=OperationType.UPDATE.value,
            entity_type="ServerApplication",
            entity_id=entity_id,
            operator=operator,
            details="更新申请单信息",
        )
        return entity


