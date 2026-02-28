# Multi-Agent AI CRM 快速参考

## 🚀 一分钟快速启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key（编辑 .env）
DEEPSEEK_API_KEY=your_key_here

# 3. 初始化
python tools/init_tools.py && python knowledge/init_kb.py

# 4. 测试
python test_multi_agent.py

# 5. 启动
uvicorn main:app --reload
```

---

## 📦 核心模块速查

| 模块 | 路径 | 用途 |
|------|------|------|
| Prompts | `prompts/` | YAML 模板管理 |
| Memory | `memory/` | 记忆管理 |
| Knowledge | `knowledge/` | RAG 知识库 |
| Tools | `tools/` | 工具系统 |
| Workflow | `workflow/` | 工作流编排 |
| Config | `config/` | 配置管理 |

---

## 🤖 Agent 速查

### Data Agent

```python
from agents.data_agent import DataAgent
from tools.init_tools import init_all_tools

init_all_tools()
agent = DataAgent()

# 挖掘线索
leads = agent.execute_mining("K12教育", {"location": "北京"})

# 补全数据
enriched = agent.enrich_data("公司名称")

# 查看记忆
print(agent.memory.get_context_summary())
```

### SDR Agent

```python
from agents.sdr_agent import SDRAgent

agent = SDRAgent()

# 评分
score = agent.calculate_score({
    "name": "公司名",
    "industry": "K12教育",
    "size": "1000+",
    "financing": "已上市",
    "contacts": [{"is_decision_maker": True}]
})

print(f"总分: {score['total_score']}")
print(f"推荐: {score['recommendation']}")
```

### Sales Agent

```python
from agents.sales_agent import SalesAgent

agent = SalesAgent()

# 生成策略
strategy = agent.generate_sales_strategy({
    "name": "公司名",
    "industry": "K12",
    "ai_score": 85
})

# 对话分析
intent = agent.identify_intent_objection("价格太贵了")
sentiment = agent.analyze_sentiment("价格太贵了")

# RAG 检索
results = agent.search_knowledge_base_rag("价格异议")
```

---

## 🛠️ 工具系统速查

```python
from tools.tool_registry import get_tool_registry
from tools.init_tools import init_all_tools

# 初始化
init_all_tools()

# 获取注册表
registry = get_tool_registry()

# 查看所有工具
print(f"工具数量: {len(registry)}")
print(f"分类: {registry.list_categories()}")

# 使用工具
tool = registry.get_tool('search_companies')
result = tool.execute(query="K12", filters={})
print(f"成功: {result.success}")
print(f"数据: {result.data}")
```

---

## 📚 RAG 知识库速查

```python
from knowledge.vector_store import VectorStore
from knowledge.rag_retriever import RAGRetriever

# 初始化
vector_store = VectorStore()
retriever = RAGRetriever(vector_store)

# 检索话术
scripts = retriever.retrieve_sales_script("价格异议", top_k=3)

# 检索产品信息
info = retriever.retrieve_product_info("定价", top_k=2)

# 通用检索
results = retriever.retrieve("如何开场白？", top_k=5)
```

---

## 🔄 工作流速查

```python
from workflow.lead_qualification_workflow import LeadQualificationWorkflow
from workflow.langgraph_orchestrator import MultiAgentOrchestrator
from agents.data_agent import DataAgent
from agents.sdr_agent import SDRAgent
from agents.sales_agent import SalesAgent

# 方式1：自定义工作流
workflow = LeadQualificationWorkflow(
    workflow_id="wf001",
    data_agent=DataAgent(),
    sdr_agent=SDRAgent()
)
state = workflow.execute_with_monitoring({
    "query": "K12",
    "filters": {}
})

# 方式2：LangGraph
orchestrator = MultiAgentOrchestrator(
    data_agent=DataAgent(),
    sdr_agent=SDRAgent(),
    sales_agent=SalesAgent()
)
final_state = orchestrator.execute("北京K12", {})
```

---

## 💾 记忆管理速查

```python
from memory.agent_memory import AgentMemory
from memory.conversation_memory import ConversationMemory

# Agent 记忆
memory = AgentMemory('TestAgent', max_history=20)
memory.add_action('test', input_data, output_data)
memory.add_decision('decision_id', reason='...', confidence=0.9)
print(memory.get_context_summary())

# 对话记忆
conv = ConversationMemory('session_001', max_turns=20)
conv.add_message('user', '你好')
conv.add_message('assistant', '您好！')
print(conv.get_conversation_summary())
```

---

## 📝 Prompt 管理速查

```python
from prompts.prompt_loader import get_prompt_loader

loader = get_prompt_loader()

# 获取系统提示
system = loader.get_system_prompt('data_agent')

# 渲染模板
prompt = loader.get_template(
    'sdr_agent',
    'scoring_prompt',
    customer_name='公司名',
    industry='K12',
    size='1000+',
    financing='已上市',
    business_info='{}',
    risk_info='{}'
)

# 获取参数
params = loader.get_parameters('sales_agent')
# {'temperature': 0.7, 'max_tokens': 3000}
```

---

## ⚙️ 配置速查

### Agent 配置

编辑 `config/agents.yaml`：

```yaml
data_agent:
  enabled: true
  max_results: 20

sdr_agent:
  score_threshold: 70
  auto_assign: false

sales_agent:
  rag_enabled: true
  suggestion_count: 3
```

### 模型配置

```python
from config.model_config import (
    DATA_AGENT_CONFIG,
    SDR_AGENT_CONFIG,
    SALES_AGENT_CONFIG
)

print(DATA_AGENT_CONFIG.temperature)  # 0.3
print(SDR_AGENT_CONFIG.temperature)   # 0.2
print(SALES_AGENT_CONFIG.temperature) # 0.7
```

---

## 🐛 常见问题

### Q: Agent 初始化失败

```python
# 确保先初始化工具
from tools.init_tools import init_all_tools
init_all_tools()
```

### Q: RAG 检索无结果

```bash
# 重新初始化知识库
python knowledge/init_kb.py
```

### Q: Prompt 未生效

```python
# 重新加载 Prompt
agent.prompt_loader.reload()
```

### Q: 工具未注册

```python
# 检查工具注册
from tools.tool_registry import get_tool_registry
registry = get_tool_registry()
print(registry.get_tool_names())
```

---

## 📞 快速调试

### 查看 Agent 记忆

```python
# 导出记忆数据
memory_data = agent.memory.to_dict()
import json
print(json.dumps(memory_data, indent=2, ensure_ascii=False))
```

### 查看工作流状态

```python
# 工作流可视化
print(workflow.visualize())

# 状态摘要
summary = workflow.get_status_summary()
print(json.dumps(summary, indent=2))
```

### 查看知识库状态

```python
# 知识库统计
stats = vector_store.get_stats()
print(stats)
# {'status': 'active', 'document_count': 50}
```

---

## 📚 文档导航

| 文档 | 用途 | 适合人群 |
|------|------|---------|
| `README.md` | 项目总览 | 所有人 |
| `QUICK_START.md` | 快速启动 | 开发者 |
| `ARCHITECTURE.md` | 完整架构 | 架构师 |
| `AGENTS_GUIDE.md` | Agent 使用 | 开发者 |
| `QUICK_REFERENCE.md` | 快速参考 | 所有人 |
| `IMPLEMENTATION_SUMMARY.md` | 实施总结 | PM/Tech Lead |

---

## 🎯 测试命令

```bash
# 完整测试
python test_multi_agent.py

# 单独测试
python -c "from agents.data_agent import DataAgent; print('OK')"
python -c "from agents.sdr_agent import SDRAgent; print('OK')"
python -c "from agents.sales_agent import SalesAgent; print('OK')"

# 工具测试
python tools/init_tools.py

# 知识库测试
python knowledge/init_kb.py
```

---

*这是你的快速参考手册，遇到问题先查这里！*

🚀 **祝开发愉快！**
