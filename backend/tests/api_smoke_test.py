import os

import httpx


BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8080")


def main() -> None:
    print(f"Using base url: {BASE_URL}")
    with httpx.Client(base_url=BASE_URL, timeout=30) as client:
        # 健康检查
        resp = client.get("/health")
        resp.raise_for_status()
        body = resp.json()
        assert body["code"] == 0
        print("✔ /health ok")

        # 资料模板
        resp = client.get("/api/v1/server-applications/requirements")
        resp.raise_for_status()
        body = resp.json()
        assert body["code"] == 0 and len(body["data"]) > 0
        print("✔ /api/v1/server-applications/requirements ok")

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
        resp.raise_for_status()
        body = resp.json()
        assert body["code"] == 0
        app_id = body["data"]["id"]
        print("✔ POST /api/v1/server-applications ok, id =", app_id)

        # 查询单个
        resp = client.get(f"/api/v1/server-applications/{app_id}")
        resp.raise_for_status()
        body = resp.json()
        assert body["code"] == 0
        print("✔ GET /api/v1/server-applications/{id} ok")

        # 分页查询
        resp = client.get("/api/v1/server-applications?page=1&size=10")
        resp.raise_for_status()
        body = resp.json()
        assert body["code"] == 0
        print("✔ GET /api/v1/server-applications ok")

        # 重新生成配置方案
        resp = client.post(f"/api/v1/server-applications/{app_id}/generate-plan")
        resp.raise_for_status()
        body = resp.json()
        assert body["code"] == 0
        print("✔ POST /api/v1/server-applications/{id}/generate-plan ok")

        # 删除
        resp = client.delete(f"/api/v1/server-applications/{app_id}")
        resp.raise_for_status()
        body = resp.json()
        assert body["code"] == 0
        print("✔ DELETE /api/v1/server-applications/{id} ok")

    print("All API smoke tests passed.")


if __name__ == "__main__":
    main()

