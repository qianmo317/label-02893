## 系统架构设计

```mermaid
flowchart TD
    A[业务申请人\n(前端/调用方)] --> B[API 网关 / FastAPI 控制层\nController]
    B --> C[服务层 Service\n业务逻辑与校验]
    C --> D[大模型服务封装\nLLMService]
    C --> E[仓储层 Repository\nSQLAlchemy]
    E --> F[(MySQL 8.0\n政务云数据库)]
    D --> G[规则引擎 / 外部大模型 API\n可插拔]

    C --> H[操作日志记录\nlogging]
```

## ER 图设计

```mermaid
erDiagram
    SERVER_APPLICATION {
        bigint id PK "主键"
        varchar applicant_name "申请人姓名"
        varchar department "申请部门"
        varchar contact_email "联系邮箱"
        varchar contact_phone "联系电话"
        varchar project_name "项目名称"
        text project_description "项目/系统描述"
        varchar data_level "数据等级/敏感级别"
        varchar availability_requirement "可用性与容灾要求"
        int concurrency_estimate "预估并发数"
        int data_volume_estimate_gb "数据量估算(GB)"
        boolean external_network_needed "是否需要外网访问"
        varchar external_audience_desc "外网访问对象描述"
        varchar database_type_preference "数据库类型偏好"
        json generated_plan "生成的服务器配置方案(JSON)"
        varchar status "申请单状态"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }

    OPERATION_LOG {
        bigint id PK "主键"
        varchar operation_type "操作类型(CREATE/UPDATE/DELETE)"
        varchar entity_type "实体类型"
        bigint entity_id "实体主键"
        varchar operator "操作人"
        text details "操作详情"
        datetime created_at "创建时间"
    }
```

## 接口清单（按 Controller 分组）

### ServerApplicationController

- **GET `/health`**
  - 描述：健康检查接口。
  - 入参：无。
  - 出参：统一响应格式，`data` 为简单状态信息。

- **GET `/api/v1/server-applications/requirements`**
  - 描述：返回政务云服务器申请需要提交的资料清单（字段说明、必填程度、示例等）。
  - 入参：无。
  - 出参：统一响应格式，`data` 为资料项列表。

- **POST `/api/v1/server-applications`**
  - 描述：创建政务云服务器申请单，可选是否同步生成服务器配置方案。
  - 入参：申请资料表单（业务信息、数据等级、并发与容量估算、网络与数据库需求等）、`auto_generate_plan` 标志。
  - 出参：统一响应格式，`data` 为创建后的申请单详情（包含生成的服务器配置方案）。

- **GET `/api/v1/server-applications/{id}`**
  - 描述：根据 ID 查询单个申请单详情。
  - 入参：路径参数 `id`。
  - 出参：统一响应格式，`data` 为对应申请单详情。

- **GET `/api/v1/server-applications`**
  - 描述：分页查询申请单列表。
  - 入参：查询参数 `page`（页码，从 1 开始）、`size`（每页数量）、可选过滤条件（如项目名称关键字、状态等）。
  - 出参：统一响应格式，`data` 为包含 `items`、`total`、`page`、`size` 的分页结果。

- **POST `/api/v1/server-applications/{id}/generate-plan`**
  - 描述：基于已有申请资料重新生成服务器配置方案。
  - 入参：路径参数 `id`，可选参数用于覆盖部分估算指标。
  - 出参：统一响应格式，`data` 为更新后的申请单详情（含最新服务器配置方案）。

- **DELETE `/api/v1/server-applications/{id}`**
  - 描述：删除申请单（简单实现为物理删除，也可扩展为逻辑删除）。
  - 入参：路径参数 `id`。
  - 出参：统一响应格式，`data` 通常为空或返回被删除记录的简单信息。

> 统一响应格式为：`{ "code": number, "message": string, "data": any }`，其中 `code = 0` 表示成功，非 0 表示业务或系统错误。

