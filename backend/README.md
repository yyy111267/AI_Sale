# Multi-Agent AI CRM Backend

> 基于 LangChain + LangGraph 的智能客户关系管理系统后端

## 🌟 项目特色

- ✅ **Multi-Agent 架构** - 3 个智能 Agent 协作
- ✅ **Prompt 工程化** - YAML 配置，支持版本管理
- ✅ **记忆管理** - 上下文感知，决策可追溯
- ✅ **RAG 知识库** - 语义检索，准确可靠
- ✅ **工具系统** - 规范化工具定义和注册
- ✅ **工作流编排** - LangGraph + Human-in-the-Loop

## 🚀 快速开始

### 前置要求

- Python 3.9+
- DeepSeek API Key

### 安装运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY

# 3. 初始化工具和知识库
python tools/init_tools.py
python knowledge/init_kb.py

# 4. 运行测试
python test_multi_agent.py

# 5. 启动服务
uvicorn main:app --reload
```

访问：http://localhost:8000/docs

## 📂 项目结构

```
backend/
├── agents/              # ✅ Agent 实现
│   ├── data_agent.py    # Data Agent（已重构）
│   ├── sdr_agent.py     # SDR Agent
│   └── sales_agent.py   # Sales Agent
│
├── prompts/             # ✅ Prompt 模板
│   ├── prompt_loader.py
│   └── data_agent/
│       ├── system_prompt.yaml
│       ├── query_parser.yaml
│       └── search_strategy.yaml
│
├── memory/              # ✅ 记忆管理
│   ├── agent_memory.py
│   └── conversation_memory.py
│
├── knowledge/           # ✅ RAG 知识库
│   ├── vector_store.py
│   ├── rag_retriever.py
│   ├── init_kb.py
│   └── data/
│       ├── sales_scripts.txt
│       └── product_manual.txt
│
├── tools/               # ✅ 工具系统
│   ├── base_tool.py
│   ├── tool_registry.py
│   ├── external_tools.py
│   ├── crm_tools.py
│   └── init_tools.py
│
├── workflow/            # ✅ 工作流编排
│   ├── base_workflow.py
│   ├── retry_policy.py
│   ├── human_feedback.py
│   ├── lead_qualification_workflow.py
│   └── langgraph_orchestrator.py
│
├── config/              # ✅ 配置管理
│   ├── agent_config.py
│   ├── model_config.py
│   └── agents.yaml
│
├── api/                 # FastAPI 路由
├── models/              # 数据库模型
├── schemas/             # Pydantic Schema
├── main.py              # 启动入口
└── test_multi_agent.py  # 测试脚本
```

## 🤖 Agent 介绍

### 1. Data Agent - 数据挖掘专家 ✅

**职责**：
- 从外部数据源挖掘潜在客户线索
- 补全企业工商信息、融资情况
- 数据清洗和格式化

**工程化特性**：
- ✅ Prompt 工程化（3个 YAML 模板）
- ✅ AgentMemory（记录操作和决策）
- ✅ 工具注册表集成

**示例**：
```python
from agents.data_agent import DataAgent
agent = DataAgent()
leads = agent.execute_mining("K12教育", filters={"location": "北京"})
print(agent.memory.get_context_summary())  # 查看操作历史
```

### 2. SDR Agent - 智能评分专家 ✅

**职责**：
- 基于 BANT 模型的多维度评分
- 自动识别高意向客户
- 生成跟进建议

**评分维度**：
- Firmographics（企业画像）：30分
- Behavioral Intent（行为意图）：40分
- Stakeholder Authority（决策人参与度）：30分

**工程化特性**：
- ✅ Prompt 工程化（3个 YAML 模板）
- ✅ AgentMemory（记录评分决策）
- ✅ 工具注册表集成

**示例**：
```python
from agents.sdr_agent import SDRAgent
agent = SDRAgent()
score_result = agent.calculate_score(customer_data)
print(f"总分: {score_result['total_score']}")
print(f"推荐: {score_result['recommendation']}")
```

### 3. Sales Agent - 销售辅助专家 ✅

**职责**：
- 实时分析客户对话
- 推荐最佳回复话术（基于 RAG）
- 预测赢单率
- 风险预警

**工程化特性**：
- ✅ Prompt 工程化（4个 YAML 模板）
- ✅ AgentMemory + ConversationMemory
- ✅ RAG 知识库集成
- ✅ 工具注册表集成

**示例**：
```python
from agents.sales_agent import SalesAgent
agent = SalesAgent()
strategy = agent.generate_sales_strategy(customer_data)
print(f"策略: {strategy['approach']}")
print(f"建议: {strategy['recommendations']}")
```

---

## 🧪 测试

### 运行完整测试

```bash
python test_multi_agent.py
```

### 单独测试模块

```python
# 测试 Prompt 加载
from prompts.prompt_loader import get_prompt_loader
loader = get_prompt_loader()
print(loader.get_system_prompt('data_agent'))

# 测试记忆管理
from memory.agent_memory import AgentMemory
memory = AgentMemory('TestAgent')
memory.add_action('test', {'input': 'data'}, {'output': 'result'})
print(memory.get_context_summary())

# 测试 RAG
from knowledge.vector_store import VectorStore
from knowledge.rag_retriever import RAGRetriever
vector_store = VectorStore()
retriever = RAGRetriever(vector_store)
results = retriever.retrieve("如何处理价格异议？", top_k=3)

# 测试工具
from tools.init_tools import init_all_tools
from tools.tool_registry import get_tool_registry
init_all_tools()
registry = get_tool_registry()
search_tool = registry.get_tool('search_companies')
result = search_tool.execute(query="K12教育")

# 测试工作流
from agents.data_agent import DataAgent
from agents.sdr_agent import SDRAgent
from workflow.lead_qualification_workflow import LeadQualificationWorkflow
from tools.init_tools import init_all_tools

init_all_tools()
workflow = LeadQualificationWorkflow(
    workflow_id="test_001",
    data_agent=DataAgent(),
    sdr_agent=SDRAgent()
)
state = workflow.execute_with_monitoring({
    "query": "K12教育",
    "filters": {"location": "北京"}
})
```

---

## 📖 文档

| 文档 | 说明 |
|------|------|
| `ARCHITECTURE.md` | 完整系统架构 |
| `QUICK_START.md` | 快速启动指南 |
| `IMPLEMENTATION_SUMMARY.md` | 实施总结 |
| `COMPLETION_REPORT.md` | 完成报告 |
| `architecture_visualization.html` | 架构可视化（浏览器打开）|

---

## 🔧 配置

### 环境变量（`.env`）

```env
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DATABASE_URL=sqlite:///./crm.db
```

### Agent 配置（`config/agents.yaml`）

```yaml
data_agent:
  enabled: true
  max_results: 20
  enrichment_enabled: true

sdr_agent:
  score_threshold: 70
  auto_assign: false

sales_agent:
  rag_enabled: true
  suggestion_count: 3
```

---

## 🎯 核心功能

### 1. Prompt 工程化

```python
# 加载 Prompt
loader = get_prompt_loader()
system_prompt = loader.get_system_prompt('data_agent')

# 渲染模板
prompt = loader.get_template('data_agent', 'query_parser', query="K12")
```

### 2. 记忆管理

```python
# Agent 记忆
memory = AgentMemory('DataAgent')
memory.add_action('parse_query', input_data, output_data)
memory.add_decision('search_keywords', reason='...', confidence=0.8)

# 对话记忆
conv_memory = ConversationMemory(session_id='session_001')
conv_memory.add_message('user', '你们的价格是多少？')
conv_memory.add_message('assistant', '我们有三个套餐...')
```

### 3. RAG 知识库

```python
# 初始化
vector_store = VectorStore()
retriever = RAGRetriever(vector_store)

# 检索话术
scripts = retriever.retrieve_sales_script(scenario="价格异议", top_k=3)

# 检索产品信息
info = retriever.retrieve_product_info(query="定价方案", top_k=2)
```

### 4. 工具系统

```python
# 注册工具
registry = get_tool_registry()
registry.register(SearchCompaniesTool(), category='external')

# 使用工具
tool = registry.get_tool('search_companies')
result = tool.execute(query="K12", filters={})

# 转换为 LangChain Tool
langchain_tools = registry.to_langchain_tools(category='external')
```

### 5. 工作流编排

```python
# 方式1：自定义工作流
workflow = LeadQualificationWorkflow(workflow_id="wf001", ...)
state = workflow.execute_with_monitoring(initial_data)

# 方式2：LangGraph 编排
orchestrator = MultiAgentOrchestrator(data_agent, sdr_agent, sales_agent)
final_state = orchestrator.execute(query="K12", filters={})
```

---

## 🐛 故障排查

### Q: ModuleNotFoundError

**解决**：
```bash
pip install -r requirements.txt
```

### Q: 知识库为空

**解决**：
```bash
python knowledge/init_kb.py
```

### Q: 工具未注册

**解决**：
```bash
python tools/init_tools.py
```

### Q: Chroma 版本问题

**解决**：
```bash
pip uninstall chromadb
pip install chromadb==0.4.22
```

---

## 📈 性能指标

- **Data Agent**：挖掘 20 条线索 < 10 秒
- **SDR Agent**：评分 20 条线索 < 5 秒
- **Sales Agent**：生成建议 < 3 秒
- **完整工作流**：< 30 秒
- **内存占用**：< 1GB

---

## 🎓 技术栈

- **Framework**: FastAPI, LangChain, LangGraph
- **LLM**: DeepSeek API
- **Vector DB**: Chroma
- **Database**: SQLite
- **Template Engine**: Jinja2
- **Config Format**: YAML

---

## 📝 开发规范

### 添加新 Agent

1. 创建 `prompts/your_agent/` 目录
2. 添加 Prompt YAML 文件
3. 继承基类并使用 PromptLoader、Memory
4. 注册到工作流

### 添加新工具

1. 继承 `BaseTool` 类
2. 实现必需方法（get_name, get_description, _execute）
3. 注册到 ToolRegistry

### 添加新 Prompt

1. 在 `prompts/agent_name/` 下创建 YAML 文件
2. 定义 template 和 variables
3. 使用 `prompt_loader.get_template()` 加载

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

MIT License

---

## 🎉 开始使用

```bash
# 一键启动
python test_multi_agent.py
```

祝您使用愉快！🚀
