# 智能实验室预约系统（前后端分离）

![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Vue](https://img.shields.io/badge/Vue-3.5-4FC08D?logo=vue.js&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![Element Plus](https://img.shields.io/badge/Element%20Plus-2.14-409EFF)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C)

一个把「实验室预约」做成**对话即预约**的全栈项目：前端 **Vue 3 + Vite + Element Plus**，后端 **FastAPI + SQLAlchemy + MySQL**，AI 部分由 **LangGraph** 编排工具调用，知识库使用 **ChromaDB + BGE 中文向量模型**，回答通过 SSE 流式推送到页面。前后端分离部署，开箱即用。

> 本项目为课程 / 学习用途，预约数据与知识库文档均为示例内容，不对应真实实验室。

## 账号

- 学生账号：登录页自助注册，注册接口固定创建 `student` 角色
- 管理员账号：注册后手动提权（注册接口不提供管理员选项）

```sql
UPDATE lab_agent.users SET role = 'admin' WHERE username = '你的账号';
```

提权后重新登录，即可看到预约审核、实验室管理、设备管理、用户管理菜单。

## 功能清单

**学生端**
- 工作台：当前身份与系统概览
- 实验室列表：按名称检索开放实验室，查看设备并发起预约
- 我的预约：按状态筛选，取消待审核预约
- 个人中心：修改资料、上传头像、修改密码

**管理员端**
- 数据概览：实验室、设备、预约等基础信息
- 实验室管理：新增、编辑、删除，维护位置 / 容量 / 开放时间 / 封面图
- 设备管理：设备增删改查、绑定所属实验室、维修状态
- 预约审核：通过或拒绝待审核预约
- 用户管理：检索、新增、修改、删除、启用 / 禁用、角色调整

**AI 智能助手**
- 流式对话：SSE 逐字输出，过程区展示工具调用状态
- 知识问答：检索预约规则、安全规范、开放时间、设备使用说明
- 真实数据查询：查询开放实验室与实验室设备
- 自然语言预约：确认信息后直接落库生成预约单，进入待审核

## 运行截图

> 仓库未附带截图，将真实截图放入 `docs/screenshots/` 下的同名文件即可自动生效。

**登录页** — JWT 登录与自助注册

![登录](docs/screenshots/login.png)

**工作台** — 身份信息与系统概览

![工作台](docs/screenshots/home.png)

**实验室列表** — 分类检索与预约入口

![实验室列表](docs/screenshots/lab-list.png)

**AI 智能助手** — 流式回答与工具调用过程

![AI 助手](docs/screenshots/ai-chat.png)

**后台管理** — 实验室、设备、预约审核与用户管理

![后台管理](docs/screenshots/admin.png)

## 技术栈

| 端 | 技术 |
| --- | --- |
| 前端 | Vue 3.5（Composition API）、Vite 8、Element Plus 2.14、Vue Router 5、Pinia 4、Axios、marked + DOMPurify |
| 后端 | FastAPI 0.115、Uvicorn、SQLAlchemy 2.0、Pydantic Settings、PyJWT、bcrypt |
| 数据 | MySQL + PyMySQL（表结构启动时自动创建） |
| AI | LangGraph 1.2、langchain-openai、OpenAI 兼容大模型、SSE 流式输出 |
| 知识库 | ChromaDB 1.5、sentence-transformers 6.0（`BAAI/bge-small-zh-v1.5`） |

前后端均为独立工程，无共享构建流程；后端开发态由 Uvicorn 热重载，前端由 Vite 代理 `/api`、`/uploads`。

## 关键实现：流式 Agent 与 RAG

- **SSE 流式对话**：`POST /api/ai/chat/stream` 返回 `text/event-stream`，逐条推送 `status / tool_start / tool_end / token / done / error` 事件；前端用 `fetch` 读取流并实时渲染，`done` 不重复携带全文，避免流量翻倍。
- **LangGraph 工具循环**：图结构为 `START → agent →（有 tool_call）tools → agent → END`，工具结果回灌模型后继续生成，`recursion_limit` 限制步数防止空转。
- **Agent 工具集**：`search_lab_docs`（知识库检索）、`list_open_labs`（开放实验室查询）、`list_lab_equipments`（设备查询）、`create_lab_reservation`（预约落库）、`get_today`（日期换算）。
- **安全约束**：提交预约前必须向用户复述实验室 / 设备、日期与起止时间并取得明确确认；缺少 ID 时先查询真实数据，禁止编造；规则类问题优先查知识库。
- **RAG 检索**：`data/kb/*.md` 按文件整体入库，top-5 召回后用 `1 / (1 + distance)` 换算相关度，过滤低于 0.5 的片段，再取前 2 段拼接。
- **启动预热**：`lifespan` 阶段预热向量模型（约 15 秒），避免首个 AI 请求超时；同时启动每 60 秒一次的过期预约扫描任务。

## 目录结构

```
智能实验室预约系统/
├─ back/                          # 后端
│  ├─ app/
│  │  ├─ api/                     # 路由（auth/user/lab/equipment/reservation/files/ai）
│  │  ├─ models/                  # SQLAlchemy 模型（User/Lab/Equipment/Reservation）
│  │  ├─ schemas/                 # Pydantic 请求 / 响应模型
│  │  ├─ services/                # 业务层（含 kb_service、agent_service、agent_tools）
│  │  ├─ dependencies/            # JWT 鉴权依赖
│  │  ├─ common/                  # 统一响应、异常与处理器
│  │  ├─ utils/                   # jwt / password 工具
│  │  ├─ config.py                # 配置与上传限制
│  │  ├─ database.py              # engine / Session / Base
│  │  └─ main.py                  # 应用入口、CORS、静态资源、lifespan
│  ├─ data/
│  │  ├─ kb/                      # 知识库源文档（预约规则 / 安全规范 / 开放时间 / 设备使用）
│  │  └─ chroma/                  # ChromaDB 持久化目录
│  ├─ uploads/                    # 上传文件存储
│  ├─ requirements.txt
│  └─ .env                        # 数据库、JWT、LLM 配置
└─ front/                         # 前端
   ├─ src/
   │  ├─ api/                     # 按模块封装的接口函数
   │  ├─ views/                   # 登录、工作台、实验室、设备、预约、AI 对话等页面
   │  ├─ layouts/Layout.vue       # 主框架与角色菜单
   │  ├─ router/index.js          # 路由表 + Token 守卫
   │  ├─ stores/                  # Pinia
   │  ├─ utils/                   # request / auth / user 工具
   │  ├─ assets/                  # 样式与图片
   │  ├─ App.vue
   │  └─ main.js
   ├─ vite.config.js              # /api、/uploads 代理 + SSE 关闭缓冲
   ├─ package.json
   └─ .env.development            # 前端环境变量（可选）
```

## 快速开始

环境要求：

- Python 3.11+
- MySQL 5.7+ / 8.0（已创建数据库 `lab_agent`）
- Node.js ≥ 22.18（或 ≥ 24.12，随 `package.json` 的 engines）
- 可用的 OpenAI 兼容大模型接口

```bash
# 1. 建库
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS lab_agent DEFAULT CHARSET utf8mb4;"

# 2. 启动后端
cd back
pip install -r requirements.txt
# 配置 .env（见下方说明）
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
# 或使用 uv：uv run uvicorn app.main:app --reload --port 8000

# 3. 启动前端
cd front
npm install
npm run dev
```

访问地址：

- 前台：<http://localhost:5173>
- 后端接口：<http://127.0.0.1:8000/api>
- 接口文档：<http://127.0.0.1:8000/docs>

首次启动会自动建表、下载嵌入模型并预热知识库，耗时较长属正常现象。

## 主要接口

统一前缀 `/api`，除登录、注册外均需在请求头携带 `Authorization: Bearer <token>`。

### 认证与用户

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/login` | 登录，返回 token 与用户信息 |
| POST | `/api/auth/register` | 注册，固定创建 student 角色 |
| GET | `/api/user/info` | 当前用户信息（登录） |
| PUT | `/api/user/update` | 修改个人资料（登录） |
| PUT | `/api/user/password` | 修改密码（登录） |
| GET / POST / PUT / DELETE | `/api/user/list`、`/api/user`、`/api/user/:id` | 用户管理（管理员） |

### 实验室与设备

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/lab/list` | 实验室分页查询（keywords / status） |
| GET | `/api/lab/:id` | 实验室详情 |
| POST / PUT / DELETE | `/api/lab`、`/api/lab/:id` | 实验室增删改（管理员） |
| GET | `/api/equipment/list` | 设备分页查询（keywords / lab_id） |
| POST / PUT / DELETE | `/api/equipment`、`/api/equipment/:id` | 设备增删改（管理员） |

### 预约

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/reservation` | 创建预约（含时间、开放时间、冲突校验） |
| GET | `/api/reservation/list` | 预约列表；管理员看全部，学生只看自己 |
| PUT | `/api/reservation/:id/cancel` | 本人取消待审核预约 |
| PUT | `/api/reservation/:id/audit` | 审核，status 传 1（通过）或 2（拒绝） |

### 文件与 AI

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/files/upload` | 上传文件，返回 `/uploads/xxx` 访问地址 |
| POST | `/api/ai/chat/stream` | SSE 流式对话，携带完整对话历史 |

### 统一响应结构

```json
{
  "code": 200,
  "message": "请求成功",
  "data": {}
}
```

分页数据为 `{ "list": [], "total": 0 }`；业务异常统一以 `code = 400`、`message` 返回，前端可直接提示。

## 预约规则与状态流转

创建预约时依次校验：

1. 预约日期不得早于今天；当天预约的开始时间不得早于当前时间。
2. 结束时间不得小于开始时间。
3. 实验室必须存在且处于开放状态。
4. 起止时间必须落在实验室的 `open_time` ~ `close_time` 区间内。
5. 预约设备时，设备必须存在且非维修状态。
6. 冲突检测：同一实验室（设备预约则同一设备）在同一天存在待审核 / 已通过且时间重叠的预约时，拒绝提交。

状态流转：

```
提交预约 ──► 待审核 ──┬─► 已通过（管理员审核）
          (0)        ├─► 已拒绝（管理员审核）
                     ├─► 已取消（学生本人取消）
                     └─► 已取消（后台扫描：日期已过或当天时段已结束）
```

- 取消接口仅预约本人可调用，且只有「待审核」可取消。
- 审核接口仅管理员可用，只能处理「待审核」记录。
- 后台任务每 60 秒扫描一次，自动关闭过期未处理预约。

## 构建与部署

```bash
cd front && npm run build     # 前端产物输出到 dist
cd back && uvicorn app.main:app --host 0.0.0.0 --port 8000   # 后端常驻
```

部署要点：

1. 修改 `back/.env` 中的 `DATABASE_URL`、`JWT_SECRET_KEY`、`LLM_*`，不要沿用示例密钥。
2. CORS 白名单当前固定为 `localhost:5173` / `127.0.0.1:5173`，换域名需同步修改 `main.py`。
3. 前端 `dist` 交给 Nginx 托管，`/api`、`/uploads` 反向代理到后端 8000；SSE 需关闭缓冲（`proxy_buffering off`）。
4. `back/uploads` 与 `back/data/chroma` 属于运行时数据，容器部署需挂载数据卷并纳入备份。

## 数据重置与知识库

- **恢复初始状态**：清空数据库后重启后端，`Base.metadata.create_all` 会重新建表；`uploads` 中的历史文件不会自动清理。
- **重建知识库**：修改或新增 `back/data/kb/*.md` 后删除 `back/data/chroma` 目录并重启，首次启动会自动重新灌库。
- **新增知识文档**：直接放入 `data/kb/` 即可，文件名会作为检索结果中的来源标识。

## 常见问题

**前端接口 404 / 跨域？**
确认后端已在 8000 端口运行，且前端通过 Vite 代理访问 `/api`；直接写死绝对地址会绕过代理并触发 CORS。

**登录后刷新页面掉登录态？**
检查前端是否从本地存储读取 token 并注入 `Authorization` 请求头；后端依赖 `OAuth2PasswordBearer` 校验，缺失会返回 401。

**AI 第一次回答特别慢？**
嵌入模型首次加载约 15 秒，已放到 `lifespan` 预热阶段；若仍慢，检查模型下载（默认走 `hf-mirror.com` 镜像）或大模型接口连通性。

**AI 回答规则不准确？**
确认 `data/chroma` 已正确建库；另注意 `kb_service.get_embedding_fn()` 中存在一段不可达代码，会导致中文嵌入模型未生效、退回 ChromaDB 默认英文模型，建议修复后重建索引。

**管理员菜单不显示？**
菜单按 `role` 动态渲染，接口也有 `get_current_admin` 校验，需先执行 SQL 提权并重新登录。

**数据库连接失败？**
检查 MySQL 是否启动、`lab_agent` 是否已创建，以及 `.env` 中账号密码与端口是否正确。

## 说明

- 本项目仅用于学习 FastAPI、Vue 3、LangGraph 与 RAG 的工程化落地，不提供真实实验室预约服务。
- 示例知识库与商品化文案均为演示内容，请勿直接用于生产。
- 压缩包内的 `.env` 含真实密钥，公开仓库中请删除并轮换。

> （注：部分内容由豆包 AI 生成）
