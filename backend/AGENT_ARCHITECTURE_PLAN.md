# Multi-Agent AI CRM 架构重构计划

## 📊 当前状态分析

### ✅ 已完成模块

1. **agents/** - 基础 Agent 实现
   - `DataAgent`: 数据挖掘与补全（使用 LLM + Mock 工具）
   - `SDRAgent`: 智能评分（BANT 模型 + 规则引擎）
   - `SalesAgent`: 销售辅助（话术推荐 + 赢单率预测）

2. **workflows/** - LangGraph 工作流
   - `MainWorkflow`: 主工作流协调器
   - `DataWorkflow`, `SDRWorkflow`, `SalesWorkflow`: 各 Agent 工作流
   - `CRMState`: 状态管理 TypedDict

3. **models/** - 数据库模型
   - `Customer`, `Contact`, `Conversation`, `KnowledgeBase`
   - SQLAlchemy ORM 映射完整

4. **schemas/** - Pydantic 数据模型
   - API 请求/响应模型

5. **api/** - FastAPI 路由
   - 基础 CRUD 接口
   - Agent 触发端点

6. **mcp_tools/** - Mock 工具
   - `search_companies`, `enrich_company_info`（外部数据工具）
   - `get_customer`, `get_conversations`（CRM 工具）

### ❌ 核心缺失模块

#### 1. **prompts/** - Prompt 管理系统 ⚠️ 高优先级
**问题**：
- Prompt 硬编码在 Agent 类的 `__init__` 中
- 难以版本控制、A/B 测试、动态调整
- 缺少 Prompt 工程化管理

**需要实现**：
```
backend/prompts/
├── data_agent/
│   ├── system_prompt.yaml
│   ├── query_parser.yaml
│   └── search_strategy.yaml
├── sdr_agent/
│   ├── system_prompt.yaml
│   ├── scoring_prompt.yaml
│   └── recommendation.yaml
├── sales_agent/
│   ├── system_prompt.yaml
│   ├── response_generation.yaml
│   └── sentiment_analysis.yaml
└── prompt_loader.py  # Prompt 加载器
```

#### 2. **memory/** - 记忆管理 ⚠️ 高优先级
**问题**：
- 没有对话历史管理
- 每次请求都是无状态的，无法维护上下文
- 缺少 LangChain ConversationBufferMemory

**需要实现**：
```
backend/memory/
├── conversation_memory.py  # 对话记忆
├── user_context.py         # 用户上下文
├── agent_memory.py         # Agent 工作记忆
└── redis_store.py          # Redis 持久化（可选）
```

**核心功能**：
- 会话级别的对话历史
- Agent 决策记录（为什么给出这个分数/建议）
- 跨会话的用户画像积累

#### 3. **knowledge/** - RAG 知识库 ⚠️ 高优先级
**问题**：
- 目前只有 `KnowledgeBase` 数据库表
- 没有向量检索能力
- SalesAgent 的知识库搜索是简单的文本匹配

**需要实现**：
```
backend/knowledge/
├── vector_store.py      # 向量数据库封装（Chroma/FAISS）
├── rag_retriever.py     # RAG 检索器
├── embeddings.py        # Embedding 模型管理
├── data/
│   ├── product_manual.txt     # 产品手册
│   ├── sales_scripts.txt      # 话术库
│   ├── objection_handling.txt # 异议处理
│   └── case_studies.txt       # 案例库
└── init_kb.py           # 知识库初始化脚本
```

**核心功能**：
- 文档向量化存储
- 语义相似度检索
- 上下文感知的知识召回

#### 4. **tools/** - 工具系统重构 🔧 中优先级
**问题**：
- 工具分散在 `mcp_tools/` 中
- 缺少 LangChain Tool 规范封装
- 难以被 LLM 自主调用

**需要实现**：
```
backend/tools/
├── __init__.py
├── base_tool.py         # 工具基类
├── search/
│   ├── company_search.py     # 企业搜索
│   ├── web_scraper.py        # 网页抓取
│   └── api_caller.py         # API 调用
├── crm/
│   ├── customer_query.py     # 客户查询
│   ├── data_update.py        # 数据更新
│   └── report_generator.py   # 报表生成
├── analytics/
│   ├── calculator.py         # 计算器
│   └── data_analyzer.py      # 数据分析
└── tool_registry.py     # 工具注册表
```

**核心功能**：
- 符合 LangChain Tool 接口
- 支持 Function Calling
- 工具描述和参数验证

#### 5. **workflow/** 增强 🔄 中优先级
**问题**：
- 当前 LangGraph 流程过于简单
- 缺少复杂的条件分支和循环
- 没有人机协作节点（Human-in-the-Loop）

**需要增强**：
- 人工审核节点（高分线索复核、折扣审批）
- Agent 间的信息传递和协作
- 失败重试机制
- 工作流可视化

#### 6. **config/** - 配置管理优化 🔧 低优先级
**问题**：
- 配置分散在 `config.py` 和 `.env`
- 缺少模型参数管理（Temperature, Max Tokens）
- 没有环境区分（dev/prod）

**需要实现**：
```
backend/config/
├── __init__.py
├── settings.py          # 应用配置
├── model_config.py      # LLM 模型配置
├── agent_config.py      # Agent 参数配置
└── env/
    ├── dev.yaml
    ├── prod.yaml
    └── test.yaml
```

---

## 🎯 重构开发路径

### 阶段一：Prompt 工程化（优先级 ⭐⭐⭐⭐⭐）

**目标**：将硬编码的 Prompt 抽离，实现动态加载和版本管理

**任务**：
1. 创建 `prompts/` 目录结构
2. 将各 Agent 的 Prompt 迁移到 YAML 文件
3. 实现 `PromptLoader` 类
4. 支持 Jinja2 模板变量
5. 在 Agent 类中集成 PromptLoader

**交付物**：
- `prompts/data_agent/system_prompt.yaml`
- `prompts/sdr_agent/scoring_prompt.yaml`
- `prompts/sales_agent/response_generation.yaml`
- `prompts/prompt_loader.py`

---

### 阶段二：记忆管理（优先级 ⭐⭐⭐⭐⭐）

**目标**：为 Agent 添加对话历史和上下文管理能力

**任务**：
1. 实现 `ConversationMemory` 类
2. 集成 LangChain 的 `ConversationBufferWindowMemory`
3. 在 `SalesAgent` 中添加对话历史
4. 在 `SDRAgent` 中记录历史评分
5. 可选：Redis 持久化

**交付物**：
- `memory/conversation_memory.py`
- `memory/agent_memory.py`
- Agent 类中集成 Memory

---

### 阶段三：RAG 知识库（优先级 ⭐⭐⭐⭐⭐）

**目标**：为 SalesAgent 构建语义检索的知识库

**任务**：
1. 准备知识库文档（话术库、产品手册、案例库）
2. 选择向量数据库（推荐 Chroma 或 FAISS）
3. 实现文档向量化和索引
4. 实现 RAG Retriever
5. 在 SalesAgent 中替换简单搜索为 RAG

**交付物**：
- `knowledge/vector_store.py`
- `knowledge/rag_retriever.py`
- `knowledge/data/` 知识文档
- `knowledge/init_kb.py` 初始化脚本

---

### 阶段四：工具系统重构（优先级 ⭐⭐⭐⭐）

**目标**：规范化工具定义，支持 LLM Function Calling

**任务**：
1. 定义 `BaseTool` 基类
2. 将现有工具封装为 LangChain Tool
3. 实现工具注册表
4. 在 Agent 中集成工具调用
5. 添加工具调用日志

**交付物**：
- `tools/base_tool.py`
- `tools/search/company_search.py`
- `tools/crm/customer_query.py`
- `tools/tool_registry.py`

---

### 阶段五：Workflow 增强（优先级 ⭐⭐⭐）

**目标**：增强 LangGraph 工作流，添加人机协作

**任务**：
1. 设计人工审核节点
2. 实现 Human-in-the-Loop 机制
3. 添加工作流可视化
4. 优化 Agent 间数据传递
5. 添加失败重试逻辑

**交付物**：
- `workflows/human_review.py`
- `workflows/visualization.py`
- 更新 `main_workflow.py`

---

### 阶段六：配置管理优化（优先级 ⭐⭐）

**目标**：集中管理配置，支持多环境

**任务**：
1. 创建 `config/` 目录
2. 分离应用配置和模型配置
3. 支持 YAML 配置文件
4. 环境变量覆盖
5. 配置验证

**交付物**：
- `config/settings.py`
- `config/model_config.py`
- `config/env/dev.yaml`

---

## 📋 实施顺序建议

```mermaid
graph TD
    A[阶段一: Prompt 工程化] --> B[阶段二: 记忆管理]
    A --> C[阶段三: RAG 知识库]
    B --> D[阶段四: 工具系统重构]
    C --> D
    D --> E[阶段五: Workflow 增强]
    E --> F[阶段六: 配置管理]
    F --> G[集成测试]
```

**关键路径**：
1. 先做 Prompt 工程化（所有 Agent 都依赖）
2. 并行做记忆管理和 RAG 知识库（独立模块）
3. 工具系统重构（依赖前面的基础）
4. 最后增强 Workflow 和优化配置

---

## 🎓 参考架构

### Multi-Agent 设计模式

```
┌─────────────────────────────────────────┐
│          User Input / API Request        │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│         MainWorkflow (Orchestrator)      │
│  - Route to Agent                        │
│  - Manage State                          │
│  - Handle Human-in-Loop                  │
└────────────────┬────────────────────────┘
                 │
        ┌────────┼────────┐
        │        │        │
        ▼        ▼        ▼
  ┌─────────┐ ┌──────┐ ┌───────┐
  │  Data   │ │ SDR  │ │ Sales │
  │  Agent  │ │ Agent│ │ Agent │
  └────┬────┘ └───┬──┘ └───┬───┘
       │          │        │
       │   ┌──────┴────────┤
       │   │  Shared       │
       │   │  Components   │
       │   ├───────────────┤
       │   │ • Prompts     │
       │   │ • Memory      │
       │   │ • Tools       │
       │   │ • Knowledge   │
       │   └───────────────┘
       │
       ▼
  ┌──────────────────┐
  │    Database      │
  │  (Customers,     │
  │   Conversations) │
  └──────────────────┘
```

---

## 🚀 下一步行动

**立即开始**：
1. ✅ 停止前端集成工作
2. 🔄 专注后端 Agent 核心逻辑
3. 📝 按照上述计划实施阶段一：Prompt 工程化

**需要确认的问题**：
1. 是否使用 Redis 作为 Memory 持久化？（可选，简化可用内存）
2. 向量数据库选择：Chroma（本地）还是 Pinecone（云端）？
3. 是否需要在阶段一同时完成所有三个 Agent 的 Prompt 抽离？

请确认以上计划，我将立即开始实施！
