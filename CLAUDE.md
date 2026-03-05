# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

番茄写作助手 - AI 驱动的短篇爽文写作工具，专为番茄小说平台优化。

## 一键启动

```bash
./start.sh start     # 启动服务
./start.sh stop      # 停止服务
./start.sh status    # 查看状态
./start.sh logs      # 查看日志
```

## 开发命令

### 后端 (backend/)
```bash
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

### 前端 (frontend/)
```bash
npm run dev      # 开发服务器 (port 5173)
npm run build    # 生产构建
npm run lint     # ESLint 检查
```

## 架构

```
backend/app/
├── models/          # SQLAlchemy ORM 模型
├── routers/         # FastAPI 路由
│   ├── projects.py  # 项目 CRUD
│   ├── chapters.py  # 章节管理 + AI 生成
│   ├── characters.py # 角色管理
│   └── ai.py        # AI 功能 (SSE 流式)
├── services/        # AI 服务模块
│   ├── ai_client.py     # 百炼 API 封装
│   ├── writing_service.py
│   ├── quality_service.py
│   ├── enhance_service.py
│   └── prompts/         # Prompt 模板
├── schemas/         # Pydantic 模型
├── database.py      # SQLite 连接
└── main.py          # FastAPI 入口

frontend/src/
├── components/      # React 组件
│   ├── Layout.tsx   # 三栏布局
│   ├── Editor.tsx   # TipTap 编辑器
│   ├── ProjectTree.tsx
│   ├── AIPanel.tsx
│   └── CharacterCard.tsx
├── stores/          # Zustand 状态管理
├── hooks/           # React Query API
└── types/           # TypeScript 类型
```

## 端口

| 服务 | 端口 |
|------|------|
| 前端 | 5173 |
| 后端 | 8000 |
| API 文档 | http://localhost:8000/docs |

## 添加新实体

1. 创建模型 `models/`
2. 创建 Schema `schemas/`
3. 创建路由 `routers/`
4. 注册路由 `main.py`

## AI 服务使用

```python
from app.services import continue_writing, check_shuang, check_pacing

# 续写
result = continue_writing(
    context="前文内容",
    characters="角色信息",
    instruction="续写方向"
)

# 爽点检测
analysis = check_shuang(text)

# 节奏检测
pacing = check_pacing(text)
```

## API Key 配置

在 `backend/.env` 中配置：

```env
DASHSCOPE_API_KEY=your_api_key
DASHSCOPE_BASE_URL=https://coding.dashscope.aliyuncs.com/v1
DEFAULT_MODEL=qwen3.5-plus
```