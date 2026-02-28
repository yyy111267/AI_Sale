# Multi-Agent 使用指南

## 📚 目录

1. [Data Agent](#data-agent)
2. [SDR Agent](#sdr-agent)
3. [Sales Agent](#sales-agent)
4. [工作流编排](#工作流编排)

---

## Data Agent

### 功能概述

Data Agent 负责数据挖掘和清洗工作：
- 挖掘潜在客户线索
- 补全企业信息
- 数据清洗和格式化

### 使用方法

#### 基础使用

```python
from agents.data_agent import DataAgent
from tools.init_tools import init_all_tools

# 初始化工具
init_all_tools()

# 创建 Agent
agent = DataAgent()

# 挖掘线索
leads = agent.execute_mining(
    query="K12教育",
    filters={"location": "北京"}
)

print(f"挖掘到 {len(leads)} 条线索")
for lead in leads:
    print(f"- {lead['name']}: {lead['industry']}")
```

#### 数据补全

```python
# 补全单个企业数据
enriched_data = agent.enrich_data("学而思国际教育科技")
print(enriched_data)
```

#### 查看操作历史

```python
# 查看 Agent 的操作历史
print(agent.memory.get_context_summary())

# 查看详细操作
recent_actions = agent.memory.get_recent_actions(limit=5)
for action in recent_actions:
    print(f"{action['action_type']}: {action['output']}")

# 查看决策记录
decisions = agent.memory.get_decisions()
print(decisions)
```

### Prompt 定制

Data Agent 使用 3 个 Prompt 模板：

1. **system_prompt.yaml** - 系统提示词
2. **query_parser.yaml** - 查询解析
3. **search_strategy.yaml** - 搜索策略

修改 Prompt：

```bash
# 编辑 Prompt 模板
vim backend/prompts/data_agent/query_parser.yaml

# 重新加载（自动）
# PromptLoader 会检测文件更改并重新加载
```

---

## SDR Agent

### 功能概述

SDR Agent 负责线索评分和资质审核：
- 基于 BANT 模型的多维度评分
- 自动识别高意向客户
- 生成跟进建议

### 使用方法

#### 基础评分

```python
from agents.sdr_agent import SDRAgent

# 创建 Agent
agent = SDRAgent()

# 准备客户数据
customer_data = {
    "name": "学而思国际教育科技（北京）有限公司",
    "industry": "K12在线教育",
    "size": "1000+",
    "financing": "已上市",
    "profile": {
        "business_info": {
            "registered_capital": "5亿",
            "establishment_date": "2003-01-15"
        },
        "risk_info": {
            "risk_level": "低",
            "lawsuits": 0
        }
    },
    "contacts": [
        {
            "name": "张总",
            "position": "CEO",
            "is_decision_maker": True
        }
    ]
}

# 执行评分
score_result = agent.calculate_score(customer_data)

print(f"总分: {score_result['total_score']}/100")
print(f"评分明细:")
print(f"  企业画像: {score_result['breakdown']['firmographics']}/30")
print(f"  行为意图: {score_result['breakdown']['behavioral_intent']}/40")
print(f"  决策人参与度: {score_result['breakdown']['stakeholder_authority']}/30")
print(f"推荐动作: {score_result['recommendation']}")
print(f"理由: {score_result['reasoning']}")
```

#### 查看评分决策

```python
# 查看评分决策过程
decisions = agent.memory.get_decisions('firmographics_scoring')
for decision in decisions:
    print(f"决策: {decision['reason']}")
    print(f"置信度: {decision['confidence']}")
```

### 评分标准

| 总分 | 等级 | 推荐动作 |
|------|------|---------|
| 80-100 | 🔥 Hot Lead | assign_to_ae（分配给AE）|
| 60-79 | 🌡️ Warm Lead | follow_up（SDR跟进）|
| 0-59 | ❄️ Cold Lead | nurture（进入培育池）|

### Prompt 定制

SDR Agent 使用 3 个 Prompt 模板：

1. **system_prompt.yaml** - 系统提示词
2. **scoring_prompt.yaml** - 评分逻辑
3. **behavior_analysis.yaml** - 行为分析

---

## Sales Agent

### 功能概述

Sales Agent 负责销售辅助：
- 实时对话分析
- 话术推荐（基于 RAG）
- 异议处理
- 赢单率预测

### 使用方法

#### 生成销售策略

```python
from agents.sales_agent import SalesAgent

# 创建 Agent
agent = SalesAgent()

# 准备客户数据
customer_data = {
    "name": "学而思国际教育科技（北京）有限公司",
    "industry": "K12在线教育",
    "ai_score": 85,
    "current_stage": "O2"
}

# 生成策略
strategy = agent.generate_sales_strategy(customer_data)

print(f"策略类型: {strategy['approach']}")
print(f"建议行动:")
for rec in strategy['recommendations']:
    print(f"  - {rec}")
```

#### 对话分析

```python
# 分析客户消息
customer_message = "你们的价格比竞品贵了30%，能便宜点吗？"

# 识别意图和异议
intent = agent.identify_intent_objection(customer_message)
print(f"意图: {intent['intent']}")
print(f"异议类型: {intent.get('objection_type', '无')}")

# 分析情绪
sentiment = agent.analyze_sentiment(customer_message)
print(f"情绪: {sentiment}")
```

#### RAG 知识检索

```python
# 使用 RAG 检索相关话术
rag_results = agent.search_knowledge_base_rag(
    query="价格异议",
    category="objection_handling",
    top_k=3
)

for result in rag_results:
    print(f"话术: {result['content']}")
    print(f"来源: {result['metadata']['source']}")
    print(f"相关度: {result['score']}")
```

#### 会话记忆管理

```python
# 获取会话记忆
session_id = "customer_123"
conv_memory = agent.get_conversation_memory(session_id)

# 添加消息
conv_memory.add_message('user', '你们的产品有什么优势？')
conv_memory.add_message('assistant', '我们的核心优势包括...')

# 查看对话历史
messages = conv_memory.get_messages(limit=10)
for msg in messages:
    print(f"{msg['role']}: {msg['content']}")

# 查看对话摘要
summary = conv_memory.get_conversation_summary()
print(summary)
```

### Prompt 定制

Sales Agent 使用 4 个 Prompt 模板：

1. **system_prompt.yaml** - 系统提示词
2. **conversation_analysis.yaml** - 对话分析
3. **objection_handling.yaml** - 异议处理
4. **win_rate_prediction.yaml** - 赢单率预测

---

## 工作流编排

### Lead Qualification Workflow

完整的线索资质审核工作流：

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
    workflow_id="workflow_001",
    data_agent=data_agent,
    sdr_agent=sdr_agent
)

# 执行工作流
initial_data = {
    "query": "K12教育",
    "filters": {"location": "北京"}
}

final_state = workflow.execute_with_monitoring(initial_data)

# 查看结果
print(workflow.get_status_summary())
print(workflow.visualize())
```

### LangGraph 编排

使用 LangGraph 进行 Multi-Agent 协作：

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

# 查看执行路径
print(f"执行步骤: {' → '.join(final_state['step_history'])}")
print(f"挖掘线索: {len(final_state.get('leads', []))} 条")
print(f"评分线索: {len(final_state.get('scored_leads', []))} 条")
print(f"销售建议: {len(final_state.get('sales_suggestions', []))} 条")
```

---

## 🎯 最佳实践

### 1. 工具初始化

始终在使用 Agent 前初始化工具：

```python
from tools.init_tools import init_all_tools
init_all_tools()
```

### 2. 记忆管理

定期清理记忆以避免内存占用过大：

```python
# 清理 Agent 记忆
agent.memory.clear()

# 清理会话记忆
conv_memory.clear()
```

### 3. Prompt 调优

通过修改 YAML 文件优化 Prompt：

```yaml
# prompts/sdr_agent/scoring_prompt.yaml

task: 对线索进行综合评分

template: |
  # 你的自定义 Prompt
  ...

parameters:
  temperature: 0.2  # 调整温度
  max_tokens: 2000  # 调整长度
```

### 4. RAG 知识库维护

定期更新知识库：

```bash
# 重新初始化知识库
python knowledge/init_kb.py
```

### 5. 错误处理

始终处理 Agent 可能的错误：

```python
try:
    result = agent.calculate_score(customer_data)
    if "error" in result:
        print(f"错误: {result['error']}")
except Exception as e:
    print(f"异常: {e}")
```

---

## 🐛 故障排查

### Q: Agent 初始化失败

**原因**：工具未注册或 Prompt 文件缺失

**解决**：
```python
from tools.init_tools import init_all_tools
init_all_tools()
```

### Q: RAG 检索无结果

**原因**：知识库未初始化

**解决**：
```bash
python knowledge/init_kb.py
```

### Q: Prompt 修改未生效

**原因**：PromptLoader 使用了缓存

**解决**：
```python
agent.prompt_loader.reload()
```

---

## 📚 相关文档

- `ARCHITECTURE.md` - 完整架构
- `QUICK_START.md` - 快速启动
- `README.md` - 项目总览

---

*版本：v1.0*  
*最后更新：2026-02-03*
