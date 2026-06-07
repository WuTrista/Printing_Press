# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 语言偏好

始终使用中文与用户交流。

## 项目概述

Printing Press 是一个内容生产闭环 Agent 系统，通过 LangGraph 编排多 Agent 协作，将"主题 → 小说 → 分镜 → 视频 → 评审"自动化。目标平台为抖音，MVP 阶段不接入真实视频 API。

## 常用命令

### 基础设施

```bash
# 启动 PostgreSQL + Redis（在 docker/ 目录下）
cd docker && docker compose up -d
docker compose ps          # 确认两个服务都 healthy
docker compose down        # 停止
```

### 后端 (backend/)

```bash
cd backend

# 虚拟环境（Python 3.14 需要 DYLD_LIBRARY_PATH）
source .venv/bin/activate

# 数据库迁移
alembic upgrade head
alembic revision --autogenerate -m "描述"
alembic downgrade -1

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# API 健康检查
curl http://localhost:8000/api/v1/health
```

### 前端 (frontend/)

```bash
cd frontend
npm run dev          # 开发服务器 → http://localhost:5173
npm run build        # 生产构建
npm run lint         # ESLint
```

### API 快速测试

```bash
# 创建项目
curl -s -L http://localhost:8000/api/v1/projects -X POST \
  -H 'Content-Type: application/json' \
  -d '{"theme":"测试主题","description":"可选说明"}'

# 启动工作流（会自动运行到第一个中断点）
curl -s -L http://localhost:8000/api/v1/projects/{project_id}/workflow/start -X POST

# 查询状态
curl -s -L http://localhost:8000/api/v1/projects/{project_id}/workflow/status

# 人工确认（approve 或 reject）
curl -s -L http://localhost:8000/api/v1/projects/{project_id}/workflow/confirm -X POST \
  -H 'Content-Type: application/json' \
  -d '{"decision":"approve"}'
```

## 架构

### LangGraph 工作流

```
START → init_theme → generate_story → [interrupt] human_story_review
                                              ├─ approve → generate_storyboard
                                              └─ reject  → generate_story（最多3次）
generate_storyboard → [interrupt] human_storyboard_review
                                              ├─ approve → generate_video_stub → complete → END
                                              └─ reject  → generate_storyboard
```

- **Checkpoint**: `AsyncPostgresSaver` + `AsyncConnectionPool` 持久化到 PostgreSQL
- **Human-in-the-loop**: `interrupt_before=["human_story_review", "human_storyboard_review"]`
- **重试上限**: 超过 3 次 reject 强制继续，条件边在 `_story_router` / `_storyboard_router` 中判断

### 5 个 Agent

| Agent | 文件 | LLM 调用 | 说明 |
|-------|------|---------|------|
| ThemeAgent | `agents/theme_agent.py` | 0 | 仅验证输入 |
| StoryAgent | `agents/story_agent.py` | 6 次 | 世界观→人物→大纲→情节→正文→节奏优化 |
| StoryboardAgent | `agents/storyboard_agent.py` | 1 次 | 小说转 12-20 个分镜镜头 |
| VideoAgent | `agents/video_agent.py` | 0 | Stub，返回 mock 数据 |
| ReviewAgent | `agents/review_agent.py` | N 次 | 每个启用的规则 1 次 LLM 调用 |

### LLM 客户端 (`llm/client.py`)

基于 DeepSeek API，使用 OpenAI 兼容模式 (`AsyncOpenAI`)。两个核心方法：
- `chat()` — 普通文本生成，默认 temperature 0.7
- `chat_json()` — 结构化 JSON 输出，`response_format={"type": "json_object"}`，用于评审

每次调用后有 1 秒 `asyncio.sleep` 防止 429 限流。超时 120s，自动重试 3 次。

### 数据模型（6 张表）

- **projects** — 主题、状态、风格等元数据
- **stories** — 世界观/人物/大纲/正文/情绪曲线（JSONB 字段 + 版本管理）
- **storyboards** — 镜头数组 JSONB + 总时长
- **reviews** — 评分、问题、建议、规则结果（多态关联 story/storyboard/video）
- **problem_logs** — 问题记录 + pgvector embedding(512维)
- **experience_memory** — 经验库 + pgvector embedding(512维)

### 评审规则 (`reviews/review_rules.yaml`)

YAML 可配置，MVP 5 条文本规则：剧情清晰度(25分)、开头吸引力(25分)、节奏(20分)、错别字(15分)、敏感词(15分)。`video_rules: {}` 为空扩展预留。每条规则独立 `enabled` 开关。

### API 路由

所有端点挂载在 `/api/v1` 下：
- `POST/GET/DELETE /projects` — 项目 CRUD
- `POST /projects/{id}/workflow/start` — 启动工作流
- `GET /projects/{id}/workflow/status` — 查询状态
- `POST /projects/{id}/workflow/confirm` — 人工确认(approve/reject)
- `GET /projects/{id}/stories/latest` — 最新小说
- `GET /projects/{id}/storyboards/latest` — 最新分镜
- `GET /projects/{id}/reviews` — 评审记录

### 前端页面

```
/projects              → 项目列表 + 创建弹窗
/projects/:id          → 项目详情（工作流/小说/分镜/评审 四个标签页）
/history               → 已完成项目归档
```

技术栈：React 19 + TypeScript + Vite + Ant Design 6 + React Query + React Router 7

## 关键注意事项

- **Python 3.14 兼容性**: macOS 上需要设置 `DYLD_LIBRARY_PATH=/opt/homebrew/Cellar/expat/2.8.1/lib`，已写入 `.venv/bin/activate`
- **两个数据库 URL**: `database_url` 用 `asyncpg`（异步），`database_url_sync` 用 `psycopg2`（同步/Alembic），在 `graph.py` 中需要 `replace("+psycopg2", "")` 转换
- **Session 隔离**: workflow 节点内部通过 `async_session_factory()` 创建独立 session，API 端点的 `get_db` session 与节点 session 不相通。查询前调用 `db.expire_all()` 避免 identity map 缓存陈旧数据
- **Workflow 状态**: LangGraph 的 state 通过 PostgresSaver 持久化，`thread_id = project_id`。不能直接读 project.status 判断工作流状态——需要通过 `graph.aget_state(config)` 获取
- **JSON 响应**: 小说内容来自 LLM 生成，可能包含特殊字符。API 响应本身是合法 JSON，但 Python 的 `json.loads` 对控制字符比浏览器更严格，测试脚本中优先使用 `sys.stdin.buffer.read()` + `json.loads()`
- **DeepSeek 成本**: 单次完整流程约 17 次 LLM 调用（故事 6 + 分镜 1 + 评审 5×2），总成本 < $0.01
