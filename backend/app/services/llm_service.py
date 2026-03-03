from abc import ABC, abstractmethod
from typing import Optional

import httpx

from app.core.config import settings
from app.models.schemas import (
    ServerApplicationCreate,
    ServerNodeConfig,
    NetworkPlan,
    DatabasePlan,
    ServerPlan,
)


class BaseLLMService(ABC):
    @abstractmethod
    def generate_plan(self, application: ServerApplicationCreate) -> ServerPlan:
        raise NotImplementedError


class RuleBasedLLMService(BaseLLMService):
    """
    内置规则引擎版本，用于默认环境和自动化测试。
    在生产环境可替换为 ExternalLLMService。
    """

    def generate_plan(self, application: ServerApplicationCreate) -> ServerPlan:
        concurrency = application.concurrency_estimate
        data_gb = application.data_volume_estimate_gb

        if concurrency <= 500:
            web_nodes = 2
            app_nodes = 2
            web_cpu = "2C"
            web_mem = "8GB"
            app_cpu = "4C"
            app_mem = "8GB"
        elif concurrency <= 2000:
            web_nodes = 3
            app_nodes = 3
            web_cpu = "4C"
            web_mem = "8GB"
            app_cpu = "8C"
            app_mem = "16GB"
        else:
            web_nodes = 4
            app_nodes = 4
            web_cpu = "8C"
            web_mem = "16GB"
            app_cpu = "16C"
            app_mem = "32GB"

        if data_gb <= 200:
            db_storage = 200
        elif data_gb <= 1000:
            db_storage = 500
        else:
            db_storage = 1000

        nodes = [
            ServerNodeConfig(
                role="web",
                cpu=web_cpu,
                memory=web_mem,
                storage="100GB SSD",
                count=web_nodes,
            ),
            ServerNodeConfig(
                role="app",
                cpu=app_cpu,
                memory=app_mem,
                storage="200GB SSD",
                count=app_nodes,
            ),
        ]

        db_engine = application.database_type_preference or "MySQL"
        db_plan = DatabasePlan(
            engine=f"{db_engine}",
            version="8.0",
            storage_gb=db_storage,
            ha_strategy="主从+自动故障切换",
        )

        network_plan = NetworkPlan(
            internet_access=application.external_network_needed,
            bandwidth_mbps=50 if application.external_network_needed else 10,
            security_group="最小开放策略，按需开放 80/443/3306 等端口，限制来源网段为政务专网或指定 IP",
        )

        summary = (
            f"根据项目 {application.project_name} 的并发({concurrency})与数据量({data_gb}GB)估算，"
            f"推荐 Web 节点 {web_nodes} 台、应用节点 {app_nodes} 台，数据库采用 {db_plan.engine} {db_plan.version}，"
            f"存储 {db_plan.storage_gb}GB，高可用策略 {db_plan.ha_strategy}。"
        )

        return ServerPlan(nodes=nodes, network=network_plan, database=db_plan, summary=summary)


class ExternalLLMService(BaseLLMService):
    """
    预留的真实大模型调用封装。
    若未配置 LLM_API_BASE/LLM_API_KEY，则不启用该实现。
    """

    def __init__(self) -> None:
        self.api_base = settings.llm_api_base
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model_name or "default-model"

    def generate_plan(self, application: ServerApplicationCreate) -> ServerPlan:
        if not self.api_base or not self.api_key:
            raise RuntimeError("未配置大模型服务，无法调用 ExternalLLMService")

        prompt = (
            "你是一名政务云架构师，请根据以下信息生成服务器配置方案（JSON 格式），包含 nodes、network、database 和 summary 字段。\n"
            f"申请人：{application.applicant_name}\n"
            f"部门：{application.department}\n"
            f"项目名称：{application.project_name}\n"
            f"项目描述：{application.project_description}\n"
            f"数据等级：{application.data_level}\n"
            f"可用性要求：{application.availability_requirement}\n"
            f"预估并发：{application.concurrency_estimate}\n"
            f"数据量(GB)：{application.data_volume_estimate_gb}\n"
            f"是否需要外网：{application.external_network_needed}\n"
            f"外网对象：{application.external_audience_desc}\n"
            f"数据库偏好：{application.database_type_preference}\n"
        )

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是一名资深政务云架构师。"},
                {"role": "user", "content": prompt},
            ],
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        with httpx.Client(base_url=self.api_base, timeout=60) as client:
            resp = client.post("/v1/chat/completions", json=payload, headers=headers)
            resp.raise_for_status()
            content = resp.json()

        # 这里假设大模型返回的 content 已经是符合 ServerPlan 结构的 JSON 字符串或对象
        plan_data = content.get("choices", [{}])[0].get("message", {}).get("content")
        if isinstance(plan_data, str):
            import json

            plan_data = json.loads(plan_data)

        return ServerPlan.model_validate(plan_data)


def get_llm_service() -> BaseLLMService:
    """
    工厂方法：若配置了外部大模型，则使用 ExternalLLMService，否则使用规则引擎实现。
    """
    if settings.llm_api_base and settings.llm_api_key:
        return ExternalLLMService()
    return RuleBasedLLMService()

