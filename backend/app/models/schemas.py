from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, EmailStr, field_validator


class RequirementItem(BaseModel):
    key: str = Field(..., description="字段键名")
    label: str = Field(..., description="展示名称")
    required: bool = Field(..., description="是否必填")
    description: str = Field(..., description="字段说明")
    example: str = Field(..., description="示例")


class ServerApplicationCreate(BaseModel):
    applicant_name: str = Field(..., min_length=1, max_length=64, description="申请人姓名")
    department: str = Field(..., min_length=1, max_length=128, description="申请部门")
    contact_email: EmailStr = Field(..., description="联系邮箱")
    contact_phone: str = Field(..., min_length=5, max_length=32, description="联系电话")
    project_name: str = Field(..., min_length=1, max_length=128, description="项目名称")
    project_description: str = Field(..., min_length=10, description="项目/系统描述")
    data_level: str = Field(..., description="数据等级/敏感级别，例如 内部/秘密/机密")
    availability_requirement: str = Field(..., description="可用性与容灾要求，例如 99.9% SLA，RPO/RTO 要求")
    concurrency_estimate: int = Field(..., gt=0, description="预估并发数")
    data_volume_estimate_gb: int = Field(..., gt=0, description="数据量估算(GB)")
    external_network_needed: bool = Field(..., description="是否需要外网访问")
    external_audience_desc: Optional[str] = Field(
        None, description="外网访问对象描述，例如 面向公众/特定政务网段"
    )
    database_type_preference: Optional[str] = Field(
        None, description="数据库类型偏好，例如 MySQL/PostgreSQL/国产数据库"
    )
    auto_generate_plan: bool = Field(default=True, description="是否在创建时自动生成服务器配置方案")

    @field_validator("external_audience_desc")
    @classmethod
    def validate_external_desc(cls, v: Optional[str], info):
        if info.data.get("external_network_needed") and not v:
            raise ValueError("external_network_needed 为 true 时 external_audience_desc 必填")
        return v


class ServerApplicationUpdate(BaseModel):
    project_name: Optional[str] = Field(None, max_length=128)
    project_description: Optional[str] = Field(None)
    data_level: Optional[str] = None
    availability_requirement: Optional[str] = None
    concurrency_estimate: Optional[int] = Field(None, gt=0)
    data_volume_estimate_gb: Optional[int] = Field(None, gt=0)
    external_network_needed: Optional[bool] = None
    external_audience_desc: Optional[str] = None
    database_type_preference: Optional[str] = None


class ServerNodeConfig(BaseModel):
    role: str = Field(..., description="节点角色，例如 Web、应用、数据库")
    cpu: str = Field(..., description="CPU 配置，例如 4C")
    memory: str = Field(..., description="内存配置，例如 16GB")
    storage: str = Field(..., description="存储配置，例如 200GB SSD")
    count: int = Field(..., gt=0, description="节点数量")


class NetworkPlan(BaseModel):
    internet_access: bool = Field(..., description="是否开通公网访问")
    bandwidth_mbps: int = Field(..., gt=0, description="建议带宽 Mbps")
    security_group: str = Field(..., description="安全组规则建议")


class DatabasePlan(BaseModel):
    engine: str = Field(..., description="数据库引擎，例如 MySQL 8.0")
    version: str = Field(..., description="版本")
    storage_gb: int = Field(..., gt=0, description="存储容量 GB")
    ha_strategy: str = Field(..., description="高可用策略，例如 主从+自动故障切换")


class ServerPlan(BaseModel):
    nodes: List[ServerNodeConfig]
    network: NetworkPlan
    database: DatabasePlan
    summary: str = Field(..., description="整体说明与备注")


class ServerApplicationOut(BaseModel):
    id: int
    applicant_name: str
    department: str
    contact_email: str
    contact_phone: str
    project_name: str
    project_description: str
    data_level: str
    availability_requirement: str
    concurrency_estimate: int
    data_volume_estimate_gb: int
    external_network_needed: bool
    external_audience_desc: Optional[str]
    database_type_preference: Optional[str]
    status: str
    generated_plan: Optional[ServerPlan]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PaginatedResult(BaseModel):
    total: int
    page: int
    size: int
    items: list[ServerApplicationOut]

