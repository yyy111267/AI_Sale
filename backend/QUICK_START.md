# Multi-Agent AI CRM 快速启动指南

## 📋 前置要求

- Python 3.9+
- DeepSeek API Key（获取地址：https://platform.deepseek.com/）

## 🚀 快速启动

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量

确保 `backend/.env` 文件存在并配置了 API Key：

```env
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DATABASE_URL=sqlite:///./crm.db
API_V1_PREFIX=/api/v1
```

### 3. 初始化工具和知识库

```bash
cd backend

# 初始化工具注册表
python tools/init_tools.py

# 初始化知识库
python knowledge/init_kb.py
```

预期输出：
```
==================================================
开始初始化知识库...
==================================================

[步骤 1/4] 创建向量存储...
✅ 成功加载向量库: crm_knowledge

[步骤 2/4] 清空旧数据...
✅ 已清空向量库: crm_knowledge

[步骤 3/4] 加载文档...
✅ 加载文件: sales_scripts.txt (XX 个片段)
✅ 加载文件: product_manual.txt (XX 个片段)
共加载 XX 个文档片段

[步骤 4/4] 建立向量索引...
✅ 成功添加 XX 个文档片段到向量库
✅ 向量索引建立完成

==================================================
知识库统计信息:
  - 状态: active
  - 文档数量: XX
  - 集合名称: crm_knowledge
==================================================

✅ 知识库初始化完成！
```

### 4. 启动后端服务

```bash
cd backend
uvicorn main:app --reload
```

访问：
- API 文档：http://localhost:8000/docs
- 后端服务：http://localhost:8000

### 5. 测试 Agent

#### 方式一：使用 API（推荐）

打开 http://localhost:8000/docs，测试以下端点：

**Data Agent 挖掘**：
```
POST /api/v1/agents/data/mining
{
  "query": "找上海的K12教育机构",
  "filters": {}
}
```

**SDR Agent 评分**：
```
POST /api/v1/agents/sdr/score/{customer_id}
```

**Sales Agent 建议**：
```
POST /api/v1/agents/sales/suggest
{
  "customer_id": 1,
  "conversation_content": "客户说价格太贵",
  "context": {}
}
```

#### 方式二：Python 脚本测试

```python
# test_agent.py
from agents.data_agent import DataAgent

# 测试 Data Agent
agent = DataAgent()

# 挖掘线索
leads = agent.mine_leads("K12教育")
print(f"挖掘到 {len(leads)} 条线索")
for lead in leads:
    print(f"- {lead['name']}: {lead['industry']}")

# 查看记忆
print("\n操作历史:")
print(agent.memory.get_context_summary())
```

## 📂 项目结构

```
backend/
├── agents/              # ✅ Agent 实现
│   ├── data_agent.py    # ✅ 已重构（Prompt + Memory + Tools）
│   ├── sdr_agent.py     # ⏳ 待重构
│   └── sales_agent.py   # ⏳ 待重构
│
├── prompts/             # ✅ Prompt 模板
│   ├── prompt_loader.py
│   └── data_agent/
│       ├── system_prompt.yaml
│       ├── query_parser.yaml
│       └── search_strategy.yaml
│
├── memory/              # ✅ 记忆管理
│   ├── __init__.py
│   ├── agent_memory.py
│   └── conversation_memory.py
│
├── knowledge/           # ✅ RAG 知识库
│   ├── __init__.py
│   ├── vector_store.py
│   ├── rag_retriever.py
│   ├── init_kb.py
│   ├── chroma_db/       # (自动生成)
│   └── data/
│       ├── sales_scripts.txt
│       └── product_manual.txt
│
├── tools/               # ✅ 工具系统
│   ├── __init__.py
│   ├── base_tool.py
│   ├── tool_registry.py
│   ├── external_tools.py
│   ├── crm_tools.py
│   └── init_tools.py
│
├── workflow/            # ✅ 工作流编排
│   ├── __init__.py
│   ├── base_workflow.py
│   ├── retry_policy.py
│   ├── human_feedback.py
│   ├── lead_qualification_workflow.py
│   └── langgraph_orchestrator.py
│
├── config/              # ✅ 配置管理
│   ├── __init__.py
│   ├── agent_config.py
│   ├── model_config.py
│   └── agents.yaml
│
├── models/              # 数据库模型
├── schemas/             # Pydantic Schema
├── api/                 # FastAPI 路由
├── mcp_tools/           # (旧工具，已迁移)
├── config.py            # 系统配置
├── database.py          # 数据库
├── main.py              # 启动入口
├── test_multi_agent.py  # ✅ 测试脚本
└── requirements.txt     # 依赖
```

## 🧪 功能测试

### 测试 Prompt 加载

```python
from prompts.prompt_loader import get_prompt_loader

loader = get_prompt_loader()

# 测试加载 System Prompt
system_prompt = loader.get_system_prompt('data_agent')
print(system_prompt)

# 测试模板渲染
rendered = loader.get_template(
    'data_agent',
    'query_parser',
    query="找北京的IT公司"
)
print(rendered)
```

### 测试记忆管理

```python
from memory.agent_memory import AgentMemory

memory = AgentMemory('TestAgent')

# 添加操作记录
memory.add_action(
    action_type='test',
    input_data={'query': 'test'},
    output_data={'result': 'success'}
)

# 查看历史
print(memory.get_recent_actions())
print(memory.get_context_summary())
```

### 测试 RAG 检索

```python
from knowledge.vector_store import VectorStore
from knowledge.rag_retriever import RAGRetriever

# 初始化
vector_store = VectorStore()
retriever = RAGRetriever(vector_store)

# 测试检索
results = retriever.retrieve("如何处理价格异议？", top_k=3)
for result in results:
    print(f"- {result['content'][:100]}...")
    print(f"  来源: {result['metadata']['source']}")
```

### 测试工具系统

```python
from tools.tool_registry import get_tool_registry
from tools.init_tools import init_all_tools

# 初始化工具
init_all_tools()

# 获取注册表
registry = get_tool_registry()

# 使用工具
search_tool = registry.get_tool('search_companies')
result = search_tool.execute(query="K12教育")
print(f"成功: {result.success}")
print(f"数据: {result.data}")
```

### 测试工作流

```python
from agents.data_agent import DataAgent
from agents.sdr_agent import SDRAgent
from workflow.lead_qualification_workflow import LeadQualificationWorkflow
from tools.init_tools import init_all_tools

# 初始化
init_all_tools()
data_agent = DataAgent()
sdr_agent = SDRAgent()

# 创建工作流
workflow = LeadQualificationWorkflow(
    workflow_id="test_001",
    data_agent=data_agent,
    sdr_agent=sdr_agent
)

# 执行
state = workflow.execute_with_monitoring({
    "query": "K12教育",
    "filters": {"location": "北京"}
})

# 查看结果
print(workflow.get_status_summary())
```

### 测试 Multi-Agent 编排

```python
from agents.data_agent import DataAgent
from agents.sdr_agent import SDRAgent
from agents.sales_agent import SalesAgent
from workflow.langgraph_orchestrator import MultiAgentOrchestrator
from tools.init_tools import init_all_tools

# 初始化
init_all_tools()

# 创建编排器
orchestrator = MultiAgentOrchestrator(
    data_agent=DataAgent(),
    sdr_agent=SDRAgent(),
    sales_agent=SalesAgent()
)

# 执行
final_state = orchestrator.execute(
    query="北京的K12教育机构",
    filters={"size": "1000+"}
)

print(f"执行路径: {' → '.join(final_state['step_history'])}")
```

## 🐛 常见问题

### Q1: ModuleNotFoundError: No module named 'chromadb'

**解决方案**：
```bash
pip install chromadb==0.4.22
```

### Q2: 知识库初始化失败

**原因**：DeepSeek API Key 未配置或无效

**解决方案**：
1. 检查 `.env` 文件中的 `DEEPSEEK_API_KEY`
2. 确认 API Key 有效且有余额

### Q3: Chroma 版本兼容性问题

**解决方案**：
```bash
pip uninstall chromadb
pip install chromadb==0.4.22
```

### Q4: 如何查看向量库内容？

```python
from knowledge.vector_store import VectorStore

vector_store = VectorStore()
stats = vector_store.get_stats()
print(stats)
```

### Q5: 如何重新初始化知识库？

```bash
# 直接运行初始化脚本，会自动清空旧数据
python knowledge/init_kb.py
```

## 📈 性能优化建议

1. **Prompt 缓存**：PromptLoader 默认开启缓存，避免重复读取文件
2. **向量库持久化**：Chroma 数据持久化在 `knowledge/chroma_db/`
3. **记忆大小控制**：AgentMemory 默认保留最近 20 条记录
4. **批量操作**：如果需要处理大量数据，考虑批量添加到向量库

## 🔧 调试技巧

### 1. 查看 Agent 操作历史

```python
agent = DataAgent()
# ... 执行一些操作 ...

# 导出记忆
memory_data = agent.memory.to_dict()
import json
print(json.dumps(memory_data, indent=2, ensure_ascii=False))
```

### 2. 监控 LLM 调用

```python
# 在 Agent 中添加日志
import logging
logging.basicConfig(level=logging.INFO)
```

### 3. 检查向量检索质量

```python
results = retriever.retrieve("测试查询", top_k=5)
for i, result in enumerate(results, 1):
    print(f"{i}. Score: {result['score']}")
    print(f"   Content: {result['content'][:100]}...")
```

## 📚 下一步学习

1. 阅读 `IMPLEMENTATION_SUMMARY.md` 了解架构设计
2. 阅读 `AGENT_ARCHITECTURE_PLAN.md` 了解完整规划
3. 参考 LangChain 文档学习更多 Agent 模式
4. 尝试优化 Prompt 模板提升效果

## 🆘 需要帮助？

1. 查看项目文档：`AGENT_ARCHITECTURE_PLAN.md`
2. 查看实施总结：`IMPLEMENTATION_SUMMARY.md`
3. 提 Issue 或联系开发团队

---

*祝您使用愉快！* 🚀
