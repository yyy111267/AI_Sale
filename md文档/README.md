# Multi-Agent AI CRM Demo

基于LangGraph框架的多智能体AI CRM系统演示项目。

## 项目概述

本项目实现了3个AI Agent协作的CRM系统：
- **Data Agent**: 数据挖掘与清洗
- **SDR Agent**: 线索评分与筛选
- **Sales Agent**: 销售话术推荐与赢单率预测

## 技术栈

### 后端
- FastAPI 0.104+
- LangGraph 0.2+
- LangChain 0.3+
- SQLAlchemy 2.0+
- SQLite
- DeepSeek API

### 前端
- Vue 3.4+
- Vue Router 4+
- Pinia
- Axios
- Element Plus

## 快速开始

### 环境要求
- Python 3.9+
- Node.js 18+
- DeepSeek API Key

### 后端设置

1. 进入后端目录：
```bash
cd backend
```

2. 创建虚拟环境：
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

4. 配置环境变量：
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 DeepSeek API Key
```

5. 启动服务：
```bash
uvicorn main:app --reload
```

### 前端设置

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 启动开发服务器：
```bash
npm run dev
```

访问 http://localhost:3000 查看前端界面。

## 项目结构

```
.
├── backend/              # 后端代码
│   ├── models/          # 数据模型
│   ├── agents/          # Agent实现
│   ├── workflows/       # LangGraph工作流
│   ├── mcp_tools/       # MCP工具
│   ├── api/             # API路由
│   ├── schemas/         # Pydantic模型
│   └── main.py          # 应用入口
├── frontend/            # 前端代码
│   └── src/
│       ├── views/       # 页面组件
│       ├── components/  # 通用组件
│       └── api/         # API调用
└── README.md
```

## API文档

启动后端服务后，访问 http://localhost:8000/docs 查看Swagger API文档。

## 功能特性

- ✅ 多Agent协作流程
- ✅ 线索挖掘与补全
- ✅ AI评分系统
- ✅ 实时话术推荐
- ✅ 赢单率预测
- ✅ 完整的CRM界面

## License

MIT


## 🧠 Prompt 调试指南

系统的核心 Prompt 位于 `backend/agents/prompts/` 目录下。你可以根据业务需求调整 Agent 的行为：

- **Data Agent**: 修改 `data_mining.yaml` 中的 `ICP_TEMPLATE` 可调整目标客户画像。
- **SDR Agent**: 修改 `scoring_rules.yaml` 可调整评分权重（如：调高"注册资本"的权重）。
- **Sales Agent**: 修改 `sales_playbook.yaml` 可替换销售话术库（Playbook）。

**调试技巧**：
推荐使用 DeepSeek Playground 测试 Prompt 后再更新到项目中。