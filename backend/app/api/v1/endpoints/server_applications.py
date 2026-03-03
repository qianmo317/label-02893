from typing import List

from fastapi import APIRouter, Depends, Query
from fastapi import status
from sqlalchemy.orm import Session

from app.core.deps import get_db_session
from app.core.responses import APIResponse, success
from app.models.schemas import (
    RequirementItem,
    ServerApplicationCreate,
    ServerApplicationOut,
    ServerApplicationUpdate,
    PaginatedResult,
)
from app.services.llm_service import get_llm_service
from app.services.server_application_service import ServerApplicationService


router = APIRouter()


@router.get("/requirements", response_model=APIResponse[List[RequirementItem]])
def get_requirements() -> APIResponse[List[RequirementItem]]:
    """
    返回政务云服务器申请需要提供的资料清单。
    """
    items = [
        RequirementItem(
            key="applicant_name",
            label="申请人姓名",
            required=True,
            description="提交政务云服务器申请的责任人姓名。",
            example="张三",
        ),
        RequirementItem(
            key="department",
            label="申请部门",
            required=True,
            description="所属业务部门或处室名称。",
            example="市政务服务数据管理局应用管理处",
        ),
        RequirementItem(
            key="contact_email",
            label="联系邮箱",
            required=True,
            description="用于接收审批结果、变更通知的工作邮箱。",
            example="zhangsan@gov.example.cn",
        ),
        RequirementItem(
            key="contact_phone",
            label="联系电话",
            required=True,
            description="业务及运维沟通电话（建议为办公手机）。",
            example="13800000000",
        ),
        RequirementItem(
            key="project_name",
            label="项目名称",
            required=True,
            description="申请部署的系统/项目名称，与立项名称保持一致。",
            example="市级一体化在线政务服务平台",
        ),
        RequirementItem(
            key="project_description",
            label="项目/系统描述",
            required=True,
            description="简要说明系统功能、服务对象、主要业务流程等。",
            example="用于为全市企业和群众提供 \"一网通办\" 的政务服务入口，支持事项查询、网上申报、办理进度查询等功能。",
        ),
        RequirementItem(
            key="data_level",
            label="数据等级/敏感级别",
            required=True,
            description="按照本地区数据分级分类规范填写，如：内部、秘密、机密等。",
            example="内部",
        ),
        RequirementItem(
            key="availability_requirement",
            label="可用性与容灾要求",
            required=True,
            description="如 99.9% SLA、RPO/RTO 要求、本地双活/异地容灾等。",
            example="SLA 不低于 99.9%，RPO≤30 分钟，RTO≤1 小时。",
        ),
        RequirementItem(
            key="concurrency_estimate",
            label="预估并发数",
            required=True,
            description="高峰期预计同时在线用户数或 QPS 估算，用于容量规划。",
            example="1000",
        ),
        RequirementItem(
            key="data_volume_estimate_gb",
            label="数据量估算(GB)",
            required=True,
            description="预计一年内需要存储的数据量（业务数据+日志等）。",
            example="300",
        ),
        RequirementItem(
            key="external_network_needed",
            label="是否需要外网访问",
            required=True,
            description="是否需要公网用户访问系统。如仅政务内网访问，填否。",
            example="true",
        ),
        RequirementItem(
            key="external_audience_desc",
            label="外网访问对象描述",
            required=False,
            description="如：全市公众、特定企业用户、上级部门等；仅在需要外网访问时必填。",
            example="全市公众，通过互联网访问政务服务门户。",
        ),
        RequirementItem(
            key="database_type_preference",
            label="数据库类型偏好",
            required=False,
            description="如：MySQL、PostgreSQL、国产数据库（达梦、人大金仓等），若无特殊要求可为空。",
            example="MySQL",
        ),
    ]
    return success(items)


@router.post(
    "",
    response_model=APIResponse[ServerApplicationOut],
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    payload: ServerApplicationCreate,
    db: Session = Depends(get_db_session),
) -> APIResponse[ServerApplicationOut]:
    """
    创建政务云服务器申请单，可选是否同步生成服务器配置方案。
    """
    service = ServerApplicationService(db, llm_service=get_llm_service())
    entity = service.create(payload)
    return success(ServerApplicationOut.model_validate(entity))


@router.get(
    "/{application_id}",
    response_model=APIResponse[ServerApplicationOut],
)
def get_application(
    application_id: int,
    db: Session = Depends(get_db_session),
) -> APIResponse[ServerApplicationOut]:
    """
    根据 ID 查询单个申请单详情。
    """
    service = ServerApplicationService(db, llm_service=get_llm_service())
    entity = service.get(application_id)
    return success(ServerApplicationOut.model_validate(entity))


@router.get(
    "",
    response_model=APIResponse[PaginatedResult],
)
def list_applications(
    page: int = Query(1, ge=1, description="页码，从 1 开始"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db_session),
) -> APIResponse[PaginatedResult]:
    """
    分页查询政务云服务器申请单列表。
    """
    service = ServerApplicationService(db, llm_service=get_llm_service())
    items, total = service.list_paginated(page, size)
    result = PaginatedResult(
        total=total,
        page=page,
        size=size,
        items=[ServerApplicationOut.model_validate(it) for it in items],
    )
    return success(result)


@router.post(
    "/{application_id}/generate-plan",
    response_model=APIResponse[ServerApplicationOut],
)
def regenerate_plan(
    application_id: int,
    db: Session = Depends(get_db_session),
) -> APIResponse[ServerApplicationOut]:
    """
    基于已有资料重新生成服务器配置方案。
    """
    service = ServerApplicationService(db, llm_service=get_llm_service())
    entity = service.regenerate_plan(application_id)
    return success(ServerApplicationOut.model_validate(entity))


@router.put(
    "/{application_id}",
    response_model=APIResponse[ServerApplicationOut],
)
def update_application(
    application_id: int,
    payload: ServerApplicationUpdate,
    db: Session = Depends(get_db_session),
) -> APIResponse[ServerApplicationOut]:
    """
    修改政务云服务器申请资料。
    """
    service = ServerApplicationService(db, llm_service=get_llm_service())
    entity = service.update(application_id, payload)
    return success(ServerApplicationOut.model_validate(entity))


@router.delete(
    "/{application_id}",
    response_model=APIResponse[None],
)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db_session),
) -> APIResponse[None]:
    """
    删除政务云服务器申请单。
    """
    service = ServerApplicationService(db, llm_service=get_llm_service())
    service.delete(application_id)
    return success()

