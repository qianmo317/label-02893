## How to Run

本项目提供两种运行方式：本地运行（推荐开发调试）和 Docker 一键启动。以下命令均已分别给出 macOS 与 Windows 版。

### 一、本地运行（不使用 Docker）

1. 克隆/下载本项目源码后，在终端/命令行中进入项目根目录：
  - macOS:
    - 打开 Terminal，执行：
      - `cd /path/to/label-02893`
  - Windows:
    - 打开 PowerShell 或 CMD，执行：
      - `cd C:\path\to\label-02893`
2. 创建并激活虚拟环境：
  - macOS:
    - `python3 -m venv .venv`
    - `source .venv/bin/activate`
  - Windows（PowerShell）:
    - `py -m venv .venv`
    - `.\.venv\Scripts\Activate.ps1`
  - Windows（CMD）:
    - `py -m venv .venv`
    - `.\.venv\Scripts\activate.bat`
3. 安装依赖：
  - macOS:
    - `pip install -r backend/requirements.txt`
  - Windows:
    - `pip install -r backend\requirements.txt`
4. 启动 MySQL（如使用本地已有 MySQL，可保证版本为 8.0 且创建数据库 `gov_cloud`；也可直接使用 Docker 方式，见下文）。
5. 配置环境变量（可选，若不配置将使用默认值）：
  - macOS（示例）:
    - `export DB_HOST=localhost`
    - `export DB_PORT=3306`
    - `export DB_USER=root`
    - `export DB_PASSWORD=your_password`
    - `export DB_NAME=gov_cloud`
  - Windows（PowerShell 示例）:
    - `$env:DB_HOST="localhost"`
    - `$env:DB_PORT="3306"`
    - `$env:DB_USER="root"`
    - `$env:DB_PASSWORD="your_password"`
    - `$env:DB_NAME="gov_cloud"`
6. 初始化数据库（在 MySQL 中执行建表脚本）：
  - 将 `backend/schema.sql` 内容复制到 MySQL 客户端执行，或使用命令行：
  - macOS:
    - `mysql -u root -p gov_cloud < backend/schema.sql`
  - Windows（PowerShell/CMD）:
    - `mysql -u root -p gov_cloud < backend\schema.sql`
7. 启动后端服务（默认监听 8080 端口）：
  - 进入 `backend` 目录：
    - macOS: `cd backend`
    - Windows: `cd backend`
  - 启动服务：
    - macOS: `uvicorn app.main:app --host 0.0.0.0 --port 8080`
    - Windows: `uvicorn app.main:app --host 0.0.0.0 --port 8080`
8. 访问接口与文档：
  - 健康检查：`GET http://localhost:8080/health`
  - Swagger 文档：在浏览器访问 `http://localhost:8080/docs`

### 二、使用 Docker / Docker Compose 一键启动

1. 确保已安装 Docker（Docker Desktop）与 Docker Compose：
  - macOS: 通过 Homebrew 或 Docker 官网安装 Docker Desktop。
  - Windows: 安装 Docker Desktop（需启用 WSL2 或 Hyper-V）。
2. 在项目根目录执行构建并启动：
  - macOS:
    - `docker compose up --build`
  - Windows（PowerShell/CMD）:
    - `docker compose up --build`
3. 启动完成后：
  - 后端服务地址：`http://localhost:8080`
  - Swagger 文档：`http://localhost:8080/docs`
4. 停止服务：
  - macOS:
    - 在运行 Docker 的终端中按 `Ctrl + C`，然后执行 `docker compose down`
  - Windows:
    - 在运行 Docker 的窗口中按 `Ctrl + C`，然后执行 `docker compose down`

### 三、运行自动化测试

1. 本地（不依赖 Docker，使用虚拟环境）：
  - 进入项目根目录并激活虚拟环境（参考上文步骤 2）。
  - 安装依赖后，进入 `backend` 目录：
    - macOS: `cd backend`
    - Windows: `cd backend`
  - 运行 pytest：
    - macOS: `pytest`
    - Windows: `pytest`
2. 已通过 Docker 启动服务时的接口连通性测试：
  - 确保 `docker compose up --build` 已启动服务。
  - 在项目根目录执行：
    - macOS:
      - `cd backend`
      - `python tests/api_smoke_test.py`
    - Windows:
      - `cd backend`
      - `python tests\api_smoke_test.py`

以上测试会覆盖核心接口（资料模板生成、申请单创建、分页查询、基于资料生成服务器配置等），所有测试均应通过，如失败请根据错误信息排查修复。

## Services

- **backend**: 基于 FastAPI 的政务云服务器申请后端服务，提供资料模板生成、申请单管理、服务器配置推荐等 RESTful API，监听端口 **8080**。
- **mysql**: MySQL 8.0 数据库服务，存储政务云服务器申请单及相关元数据，默认端口 **3306**（对外未暴露，仅在 Docker 网络内访问）。

## 测试账号

本项目当前未实现登录认证模块，所有接口均为开放测试环境，无需测试账号即可直接调用。
如需后续扩展为真实政务环境，可在此基础上接入统一身份认证平台（如 OAuth2、统一门户 SSO 等），并在此处补充测试账号信息。

## 题目内容

# 任务

政务云服务器申请，根据以下要求生成python代码： 
1.生成需要用户提供的资料； 
2.根据资料，使用大模型自动生成对应的服务器配置+数量+网络环境+数据库相关信息。

## 项目简介

本项目实现了一个用于「政务云服务器申请」的后端服务，提供：

- **资料模板生成接口**：告诉申请人需要准备哪些业务与技术资料，以及每项的含义与示例。
- **申请单管理接口**：创建、查看、分页查询和删除政务云服务器申请单。
- **智能配置生成接口**：基于申请资料，调用可替换的大模型服务（默认内置规则引擎，并预留真实 LLM 接口）自动生成服务器配置、数量、网络环境和数据库方案建议。

后端使用 **Python + FastAPI + SQLAlchemy + MySQL 8.0** 实现，遵循分层架构（Controller -> Service -> Repository -> Entity），并提供统一响应格式、全局异常处理、入参校验和操作日志。

## 目录结构（概览）

```text
label-02893/
├── README.md
├── docker-compose.yml
├── .gitignore
├── docs/
│   └── project_design.md
└── backend/
    ├── Dockerfile
    ├── requirements.txt
    ├── schema.sql
    └── app/
        ├── main.py
        ├── core/
        ├── api/
        ├── models/
        ├── services/
        ├── repositories/
        └── tests/
```

## API 概览

- **GET `/health`**: 健康检查。
- **GET `/api/v1/server-applications/requirements`**: 返回政务云服务器申请需要提交的资料清单（包含字段说明与示例）。
- **POST `/api/v1/server-applications`**: 创建政务云服务器申请单，并可选择同步生成服务器配置方案。
- **GET `/api/v1/server-applications/{id}`**: 获取单个申请单详情（含生成的服务器配置方案）。
- **GET `/api/v1/server-applications`**: 分页查询申请单列表，支持 page/size 参数。
- **POST `/api/v1/server-applications/{id}/generate-plan`**: 基于已有申请资料重新生成服务器配置方案。
- **DELETE `/api/v1/server-applications/{id}`**: 删除申请单（逻辑删除或物理删除，以实现为准）。

详细的字段说明与示例，请参考 Swagger 文档和 `docs/project_design.md`。

## 自动化测试说明

- **测试框架**: 使用 `pytest` 与 FastAPI 自带的 `TestClient`，对核心接口进行集成测试。
- **测试覆盖**:
  - 资料模板接口可用性。
  - 申请单创建、查询（含分页）、删除。
  - 基于资料生成服务器配置方案的完整流程。
- **运行方式**:
  - 参考「How to Run」中的“运行自动化测试”小节，所有命令均提供 macOS 与 Windows 版本。

## 后续扩展建议

- 接入真实的大模型服务（如企业内部大模型或云厂商 API），替换默认的规则引擎实现。
- 增加用户认证与权限控制（如区分业务方、运维方、审批方角色）。
- 增强操作审计能力，如将操作日志持久化并对接安全审计系统。

