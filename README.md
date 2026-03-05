# 🍅 番茄写作助手

AI 驱动的短篇爽文写作工具，专为番茄小说平台优化。

## ✨ 核心功能

### 📝 智能写作
- **AI 续写**：根据上下文自动续写，保持角色风格一致
- **AI 改写**：选中文字一键改写，支持多种改写方向
- **章节生成**：根据大纲自动生成章节内容

### 📊 质量检测
- **爽点检测**：分析爽点密度、类型、铺垫释放效果
- **节奏检测**：识别拖沓段落，给出优化建议
- **钩子检测**：评估开篇吸引力和结尾悬念
- **AI痕迹检测**：识别 AI 写作特征，给出人性化建议

### 🎯 番茄短篇优化
- 每200字必须有情节推进或情绪变化
- 禁止大段描写和心理活动
- 角色说话风格一致性检测
- 章末钩子自动生成

## 🛠 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Vite + TailwindCSS |
| 后端 | Python FastAPI + SQLAlchemy |
| 数据库 | SQLite |
| AI | 阿里云百炼 (qwen3.5-plus) |
| 状态管理 | Zustand |
| 数据请求 | React Query |
| 编辑器 | TipTap |

## 📁 项目结构

```
tomato-writer/
├── frontend/                # React 前端
│   ├── src/
│   │   ├── components/      # UI 组件
│   │   │   ├── Layout.tsx   # 三栏布局
│   │   │   ├── Editor.tsx   # TipTap 编辑器
│   │   │   ├── ProjectTree.tsx  # 项目树
│   │   │   ├── AIPanel.tsx  # AI 面板
│   │   │   └── CharacterCard.tsx
│   │   ├── stores/          # Zustand 状态
│   │   ├── hooks/           # React Query API
│   │   └── types/           # TypeScript 类型
│   └── package.json
│
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── models/          # SQLAlchemy 模型
│   │   ├── routers/         # API 路由
│   │   │   ├── projects.py
│   │   │   ├── chapters.py
│   │   │   ├── characters.py
│   │   │   └── ai.py        # AI 功能路由
│   │   ├── services/        # AI 服务模块
│   │   │   ├── ai_client.py     # 百炼 API 封装
│   │   │   ├── writing_service.py
│   │   │   ├── quality_service.py
│   │   │   ├── enhance_service.py
│   │   │   └── prompts/     # Prompt 模板
│   │   ├── schemas/         # Pydantic 模型
│   │   └── main.py
│   ├── data/                # SQLite 数据库
│   ├── .env.example
│   └── requirements.txt
│
├── start.sh                 # 一键启动脚本
├── CLAUDE.md               # Claude Code 指引
└── README.md
```

## 🚀 快速开始

### 方式一：一键启动（推荐）

```bash
# 1. 克隆项目
git clone <repository-url>
cd tomato-writer

# 2. 启动服务
./start.sh start
```

首次启动会自动安装依赖。

### 方式二：手动启动

```bash
# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端（新终端）
cd frontend
npm install
npm run dev
```

### 访问地址

| 服务 | 地址 |
|------|------|
| 前端界面 | http://localhost:5173 |
| API 文档 | http://localhost:8000/docs |
| 健康检查 | http://localhost:8000/api/health |

## 📖 启动脚本命令

```bash
./start.sh start     # 启动服务
./start.sh stop      # 停止服务
./start.sh restart   # 重启服务
./start.sh status    # 查看状态
./start.sh init      # 初始化项目
./start.sh logs      # 查看日志
./start.sh help      # 显示帮助
```

## ⚙️ 环境配置

在 `backend/` 目录下创建 `.env` 文件：

```env
# 阿里云百炼 API
DASHSCOPE_API_KEY=your_api_key_here
DASHSCOPE_BASE_URL=https://coding.dashscope.aliyuncs.com/v1
DEFAULT_MODEL=qwen3.5-plus
```

获取 API Key：[阿里云百炼控制台](https://bailian.console.aliyun.com/)

## 🔌 API 端点

### 项目管理
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/projects/` | 创建项目 |
| GET | `/api/projects/` | 列出项目 |
| GET | `/api/projects/{id}` | 项目详情 |
| PUT | `/api/projects/{id}` | 更新项目 |
| DELETE | `/api/projects/{id}` | 删除项目 |

### 章节管理
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/chapters/project/{id}` | 创建章节 |
| GET | `/api/chapters/project/{id}` | 章节列表 |
| PUT | `/api/chapters/{id}` | 更新章节 |
| POST | `/api/chapters/{id}/generate` | AI 生成章节 |

### AI 功能
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/ai/continue` | AI 续写 (SSE) |
| POST | `/api/ai/rewrite` | AI 改写 |
| POST | `/api/ai/check` | 质量检测 |
| POST | `/api/ai/enhance` | 一键优化 |

## 🎨 界面预览

```
┌──────────────────────────────────────────────────────────────────┐
│  🍅 番茄写作     赘婿逆袭 · 3万字           [导出] [发布]    ✨ │
├────────────┬─────────────────────────────────┬──────────────────┤
│ 📁 章节大纲 │  ✍️ 写作  📋 大纲  🔍 检查     │ ⚡ 本章健康度    │
│            │                                 │                  │
│ ▼ 第一章    │  第 1 章：签字离婚              │ 爽点密度 ████░  │
│   ✍️ 1247字 │                                 │ 节奏流畅 ██████ │
│            │  "签字！"                        │ 钩子强度 ███░░  │
│ ▶ 第二章    │                                 │                  │
│   📋 大纲   │  苏婉把离婚协议书甩在陆言面前    ├──────────────────┤
│            │  眼神里满是厌恶。                │ 快捷操作         │
│ ▶ 第三章    │                                 │ [✨续写] [🔥爽点]│
│   📋 大纲   │  三年了。入赘苏家三年，          │ [🎣钩子] [✂精简]│
│            │  他忍受了三年的冷眼和嘲讽。      ├──────────────────┤
│ 👤 角色设定 │                                 │ 🤖 AI 助手       │
│            │  "行，我签。"                    │                  │
│ ▶ 陆言     │                                 │ 检测到章末钩子   │
│   隐藏富豪  │  陆言拿起笔，却在这时——          │ 较弱，建议增加  │
│            │                                 │ 悬念...         │
│ ▶ 苏婉     │  手机响了。                      │                  │
│   态度冷漠  │                                 │ [输入消息...]    │
├────────────┴─────────────────────────────────┴──────────────────┤
│  字数: 1247    第 1 章    出场角色: [陆言] [苏婉]               │
└──────────────────────────────────────────────────────────────────┘
```

## 🧪 测试 API

```bash
# 健康检查
curl http://localhost:8000/api/health

# 创建项目
curl -X POST http://localhost:8000/api/projects/ \
  -H "Content-Type: application/json" \
  -d '{"title": "赘婿逆袭", "genre": "都市爽文"}'

# AI 续写
curl -X POST http://localhost:8000/api/ai/continue \
  -H "Content-Type: application/json" \
  -d '{"context": "他推开门，眼前的一幕让他愣住了", "instruction": "续写，加入紧张感"}'

# 爽点检测
curl -X POST http://localhost:8000/api/ai/check \
  -H "Content-Type: application/json" \
  -d '{"text": "林薇站在公司门口...", "check_type": "shuang"}'
```

## 📝 开发说明

### 添加新实体

1. 创建模型 `backend/app/models/`
2. 创建 Schema `backend/app/schemas/`
3. 创建路由 `backend/app/routers/`
4. 注册路由 `backend/app/main.py`

### 添加 AI 功能

1. 创建 Prompt 模板 `backend/app/services/prompts/`
2. 创建服务函数 `backend/app/services/xxx_service.py`
3. 添加 API 端点 `backend/app/routers/ai.py`

## 📄 License

MIT