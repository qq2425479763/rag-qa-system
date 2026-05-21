# AI 智能文档问答系统（RAG）

基于 RAG（检索增强生成）架构的智能文档问答系统。上传 PDF/TXT 文件，AI 根据文档内容回答你的问题——不是凭空编造，而是基于文档原文。

## 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| Web 框架 | FastAPI + Uvicorn | 后端接口，自动生成 Swagger 文档 |
| AI 模型 | DeepSeek-V4（兼容 OpenAI 接口） | 根据检索到的文档片段生成回答 |
| 向量模型 | sentence-transformers (multilingual-MiniLM-L12-v2) | 免费本地运行，文字转向量 |
| 向量数据库 | ChromaDB | 存储文档向量，做语义相似度检索 |
| 应用框架 | LangChain | 串联文档切分、Prompt 管理、LLM 调用 |
| 关系数据库 | SQLAlchemy + SQLite | 用户数据存储（开发环境） |
| 用户认证 | JWT + bcrypt | 注册/登录，密码哈希存储 |
| AI 调用 | langchain-openai | 统一接口，通过改 base_url 可切换任何模型 |

## 项目结构

```
rag-qa-system/
├── app/
│   ├── main.py              # FastAPI 入口，路由注册，启动初始化
│   ├── config.py            # 环境变量读取（API Key、数据库地址等）
│   ├── models/
│   │   ├── database.py      # SQLAlchemy 连接，建表，依赖注入
│   │   └── user.py          # 用户表 ORM 模型
│   ├── routers/
│   │   ├── auth.py          # 注册 / 登录接口
│   │   ├── documents.py     # 文件上传接口
│   │   └── qa.py            # 文档向量化 / RAG 问答接口
│   ├── services/
│   │   ├── auth_service.py  # JWT 签发/验证，密码哈希
│   │   └── rag_service.py   # RAG 核心：切分 → 向量化 → 检索 → 生成
│   ├── utils/
│   │   └── file_parser.py   # PDF/TXT 文本抽取
│   └── middleware/
│       └── auth_middleware.py  # JWT 验证中间件
├── requirements.txt
├── .env.example             # 配置模板（不含真实 Key）
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows
# source .venv/bin/activate    # Mac/Linux
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，填入你的 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

### 3. 启动服务

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 打开接口文档

浏览器访问 `http://localhost:8000/docs`，按顺序操作：

1. `POST /auth/register` — 注册账号
2. `POST /documents/upload` — 上传 PDF 或 TXT
3. `POST /qa/process` — 文档向量化
4. `POST /qa/ask` — 提问！

## RAG 工作流程

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌────────────┐
│ 上传文档     │ →  │ 切分成小块    │ →  │ 每块转向量   │ →  │ 存入ChromaDB │
│ PDF / TXT   │    │ 500字/块     │    │ 本地模型免费  │    │             │
└─────────────┘    └──────────────┘    └─────────────┘    └────────────┘
                                                               │
                                                               ↓
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌────────────┐
│ AI 生成回答  │ ←  │ DeepSeek-V4 │ ←  │ 拼接上下文   │ ←  │ 语义检索    │
│ 基于文档内容 │    │ temperature=0.3│   │ top-3 块    │    │ 问题转向量  │
└─────────────┘    └──────────────┘    └─────────────┘    └────────────┘
```

## 防幻觉机制

System Prompt 强制约束 AI 行为：

> "如果参考资料中没有相关信息，请直接说'该文档中未提及此内容'，不要编造答案。"

实测效果：问文档中不存在的内容 → AI 回答"该文档中未提及此内容"，不会胡编乱造。

## 设计决策

| 决策 | 原因 |
|------|------|
| 为什么用 SQLite 而不是 MySQL？ | 开发阶段零配置，SQLAlchemy 上层代码不变，生产换一行连接字符串即可 |
| 为什么用本地向量模型而不是调 API？ | 免费、离线可用、不消耗 Token |
| 为什么用 DeepSeek 而不是直接调 Claude？ | LangChain 封装了模型层，改 base_url 即可切换，开发阶段性价比更高 |
| 为什么 JWT 而不存 Session？ | 无状态认证，服务端不存登录态，水平扩展时不需要共享 Session |

## 后续规划

- [ ] 前端界面（Vue/React）
- [ ] Docker 容器化一键部署
- [ ] 生产环境切 MySQL + Redis
- [ ] 文档管理（删除、重处理）
- [ ] 单元测试 + 集成测试
