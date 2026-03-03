from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0
    assert body["data"]["status"] == "ok"


def test_requirements():
    resp = client.get("/api/v1/server-applications/requirements")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0
    assert isinstance(body["data"], list)
    assert len(body["data"]) > 0


def test_full_application_flow():
    payload = {
        "applicant_name": "张三",
        "department": "市政务服务数据管理局应用管理处",
        "contact_email": "zhangsan@gov.example.cn",
        "contact_phone": "13800000000",
        "project_name": "市级一体化在线政务服务平台",
        "project_description": "用于为全市企业和群众提供一网通办服务的政务服务平台。",
        "data_level": "内部",
        "availability_requirement": "SLA 不低于 99.9%，RPO≤30 分钟，RTO≤1 小时。",
        "concurrency_estimate": 1000,
        "data_volume_estimate_gb": 300,
        "external_network_needed": True,
        "external_audience_desc": "全市公众，通过互联网访问政务服务门户。",
        "database_type_preference": "MySQL",
        "auto_generate_plan": True,
    }

    # 创建申请单
    resp = client.post("/api/v1/server-applications", json=payload)
    assert resp.status_code == 201
    body = resp.json()
    assert body["code"] == 0
    app_id = body["data"]["id"]
    assert app_id is not None
    assert body["data"]["generated_plan"] is not None

    # 查询单个申请单
    resp = client.get(f"/api/v1/server-applications/{app_id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0

    # 分页查询列表
    resp = client.get("/api/v1/server-applications?page=1&size=10")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0
    assert "items" in body["data"]

    # 重新生成服务器配置方案
    resp = client.post(f"/api/v1/server-applications/{app_id}/generate-plan")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0
    assert body["data"]["generated_plan"] is not None

    # 删除申请单
    resp = client.delete(f"/api/v1/server-applications/{app_id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0

