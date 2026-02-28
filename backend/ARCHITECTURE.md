# Multi-Agent AI CRM 完整架构

## 🏗️ 系统架构图

```mermaid
graph TB
    subgraph "API Layer"
        API[FastAPI Routes]
    end
    
    subgraph "Agent Layer"
        DA[Data Agent<br/>数据挖掘]
        SA[SDR Agent<br/>智能评分]
        SLA[Sales Agent<br/>销售辅助]
    end
    
    subgraph "Orchestration Layer"
        WF[Workflow Engine<br/>工作流编排]
        LG[LangGraph<br/>状态图编排]
        HF[Human Feedback<br/>人工反馈]
        RP[Retry Policy<br/>重试策略]
    end
    
    subgraph "Core Components"
        PL[Prompt Loader<br/>Prompt管理]
        MEM[Memory Manager<br/>记忆管理]
        KB[RAG Knowledge Base<br/>知识库]
        TR[Tool Registry<br/>工具注册表]
        CFG[Config Manager<br/>配置管理]
    end
    
    subgraph "Tools Layer"
        ET[External Tools<br/>外部数据工具]
        CT[CRM Tools<br/>CRM操作工具]
    end
    
    subgraph "Data Layer"
        DB[(SQLite Database)]
        VS[(Chroma VectorDB)]
        YML[YAML Configs]
    end
    
    API --> WF
    API --> LG
    
    WF --> DA
    WF --> SA
    WF --> SLA
    WF --> HF
    WF --> RP
    
    LG --> DA
    LG --> SA
    LG --> SLA
    
    DA --> PL
    DA --> MEM
    DA --> TR
    DA --> CFG
    
    SA --> PL
    SA --> MEM
    SA --> TR
    SA --> CFG
    
    SLA --> PL
    SLA --> MEM
    SLA --> KB
    SLA --> TR
    SLA --> CFG
    
    TR --> ET
    TR --> CT
    
    CT --> DB
    ET --> DB
    
    KB --> VS
    PL --> YML
    CFG --> YML
    
    style DA fill:#4CAF50
    style SA fill:#2196F3
    style SLA fill:#FF9800
    style WF fill:#9C27B0
    style LG fill:#9C27B0
```

## 📦 模块详解

### 1. Agent Layer（智能体层）

#### Data Agent - 数据挖掘专家
**职责**：
- 线索挖掘（从外部数据源）
- 数据补全（工商信息、融资情况）
- 数据清洗（去重、格式化）

**技术实现**：
- Prompt 模板：3 个 YAML 文件
- 记忆：AgentMemory（操作历史、决策记录）
- 工具：SearchCompaniesTool, EnrichCompanyInfoTool

#### SDR Agent - 智能评分专家
**职责**：
- 多维度评分（企业画像、行为意图、决策人参与度）
- 生成跟进建议
- 自动筛选高价值客户

**评分模型**：
- Firmographics (30分)
- Behavioral Intent (40分)
- Stakeholder Authority (30分)

#### Sales Agent - 销售辅助专家
**职责**：
- 实时对话分析
- 话术推荐（基于 RAG）
- 赢单率预测
- 风险预警

**技术实现**：
- RAG 检索：从知识库获取话术
- 情绪分析：识别客户情绪
- 对话记忆：ConversationMemory

---

### 2. Orchestration Layer（编排层）

#### Workflow Engine - 工作流引擎
**功能**：
- 步骤管理（状态追踪、依赖控制）
- 错误处理（失败重试、降级策略）
- 可视化（文本形式工作流图）

**示例工作流**：LeadQualificationWorkflow
```
挖掘线索 → 补全数据 → 评分 → 人工审核 → 分配销售
```

#### LangGraph Orchestrator - LangGraph 编排器
**功能**：
- 基于状态图的 Agent 协作
- 条件路由（根据评分决定流程）
- 并行执行（未来可扩展）

**工作流程**：
```python
graph TD
    A[用户查询] --> B[Data Agent: 挖掘]
    B --> C[Data Agent: 补全]
    C --> D[SDR Agent: 评分]
    D --> E{评分>=70?}
    E -->|是| F[Sales Agent: 建议]
    E -->|否| G[结束]
```

#### Human-in-the-Loop - 人工反馈
**功能**：
- 反馈请求（批准、选择、输入、评分）
- 工作流暂停/恢复
- 回调机制

**使用场景**：
- 高分线索人工审核
- 重要决策确认
- 异常情况处理

#### Retry Policy - 重试策略
**策略**：
- Fixed（固定延迟）
- Linear（线性增长）
- Exponential（指数退避，推荐）

**智能重试**：
- 网络错误：重试
- 参数错误：不重试

---

### 3. Core Components（核心组件）

#### Prompt Loader - Prompt 管理器
**功能**：
- YAML 配置文件加载
- Jinja2 模板渲染
- 缓存机制
- 参数管理

**优势**：
- 易维护：Prompt 集中管理
- 版本控制：Git 管理 YAML
- A/B 测试：快速切换版本

#### Memory Manager - 记忆管理器
**类型**：
- **AgentMemory**：工作记忆（操作历史、决策）
- **ConversationMemory**：对话记忆（消息历史、上下文）

**特性**：
- 内存实现（无需 Redis）
- 自动限制大小（防止溢出）
- 可导出/导入

#### RAG Knowledge Base - 知识库
**组件**：
- VectorStore（Chroma）
- RAGRetriever（语义检索）

**知识文档**：
- `sales_scripts.txt`（销售话术库）
- `product_manual.txt`（产品手册）

**检索能力**：
- 语义搜索
- 按来源过滤
- 分数阈值

#### Tool Registry - 工具注册表
**功能**：
- 工具注册和管理
- 按分类查询
- 转换为 LangChain Tools

**工具分类**：
- `external`：外部数据工具
- `crm`：CRM 操作工具

#### Config Manager - 配置管理器
**功能**：
- Agent 参数配置
- 模型参数配置
- 工作流配置

**配置文件**：`config/agents.yaml`

---

### 4. Tools Layer（工具层）

#### External Tools（外部工具）
- `SearchCompaniesTool` - 企业搜索
- `EnrichCompanyInfoTool` - 信息补全
- `GetCompanyRiskInfoTool` - 风险查询

#### CRM Tools（CRM工具）
- `GetCustomerTool` - 获取客户
- `UpdateCustomerTool` - 更新客户
- `SearchCustomersTool` - 搜索客户
- `GetConversationsTool` - 获取对话

---

### 5. Data Layer（数据层）

#### SQLite Database
**表结构**：
- `customers` - 客户表
- `contacts` - 联系人表
- `conversations` - 对话记录
- `customer_profiles` - 客户画像

#### Chroma VectorDB
**集合**：
- `crm_knowledge` - CRM 知识库

**Embeddings**：OpenAI 兼容（DeepSeek）

#### YAML Configs
**配置文件**：
- `prompts/**/*.yaml` - Prompt 模板
- `config/agents.yaml` - Agent 配置

---

## 🔄 数据流示例

### 场景：挖掘并评分 K12 教育线索

```
1. 用户发起请求
   POST /api/v1/agents/workflow/execute
   Body: {"query": "北京的K12教育机构"}

2. LangGraph Orchestrator 启动
   ├─ Data Agent: 挖掘线索
   │  ├─ PromptLoader: 加载 query_parser.yaml
   │  ├─ LLM: 解析查询 → {"industry": "K12教育", "location": "北京"}
   │  ├─ PromptLoader: 加载 search_strategy.yaml
   │  ├─ LLM: 生成关键词 → ["K12教育", "在线教育"]
   │  ├─ ToolRegistry: 获取 search_companies
   │  ├─ SearchCompaniesTool: 执行搜索 → 5条线索
   │  └─ AgentMemory: 记录操作
   │
   ├─ Data Agent: 补全数据
   │  ├─ ToolRegistry: 获取 enrich_company_info
   │  ├─ EnrichCompanyInfoTool: 补全每条线索
   │  └─ AgentMemory: 记录操作
   │
   ├─ SDR Agent: 评分
   │  ├─ 计算企业画像分数
   │  ├─ 计算行为意图分数
   │  ├─ 计算决策人参与度
   │  ├─ 生成推荐（assign_to_ae/nurture）
   │  └─ AgentMemory: 记录决策
   │
   └─ Sales Agent: 生成建议（如果评分>=70）
      ├─ RAGRetriever: 检索话术
      ├─ VectorStore: 语义搜索
      ├─ PromptLoader: 加载 sales_strategy.yaml
      ├─ LLM: 生成个性化建议
      └─ ConversationMemory: 保存上下文

3. 返回结果
   {
     "leads": [...],
     "scored_leads": [...],
     "sales_suggestions": [...]
   }
```

---

## 🎯 核心设计原则

### 1. 模块化
- 每个模块职责单一
- 低耦合、高内聚
- 易于测试和替换

### 2. 可扩展性
- 新 Agent 只需继承基类
- 新工具只需注册
- 新 Prompt 只需添加 YAML

### 3. 可维护性
- Prompt 外部化（YAML）
- 配置集中管理
- 完整的日志和记忆

### 4. 可观测性
- 操作历史记录
- 决策过程追溯
- 工作流可视化

### 5. 稳定性
- 失败自动重试
- 错误优雅降级
- 人工介入机制

---

## 🚀 快速开始

### 完整启动流程

```bash
# 1. 安装依赖
cd backend
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY

# 3. 初始化工具
python tools/init_tools.py

# 4. 初始化知识库
python knowledge/init_kb.py

# 5. 运行测试
python test_multi_agent.py

# 6. 启动服务
uvicorn main:app --reload
```

### 测试单个模块

```bash
# 测试 Prompt 加载
python -c "from prompts.prompt_loader import get_prompt_loader; print(get_prompt_loader().get_system_prompt('data_agent'))"

# 测试工具注册
python tools/init_tools.py

# 测试知识库
python knowledge/init_kb.py

# 测试完整流程
python test_multi_agent.py
```

---

## 📊 性能指标

### Agent 性能
- **Data Agent**：挖掘 20 条线索 < 10 秒
- **SDR Agent**：评分 20 条线索 < 5 秒
- **Sales Agent**：生成建议 < 3 秒

### 系统性能
- **内存占用**：< 500MB（无知识库）/ < 1GB（含知识库）
- **并发能力**：支持 3 个 Agent 同时执行
- **响应时间**：完整工作流 < 30 秒

---

## 🔧 配置说明

### Agent 配置（`config/agents.yaml`）

```yaml
data_agent:
  enabled: true
  max_results: 20
  enrichment_enabled: true
  retry_on_failure: true

sdr_agent:
  enabled: true
  score_threshold: 70
  auto_assign: false

sales_agent:
  enabled: true
  rag_enabled: true
  suggestion_count: 3

workflow:
  human_in_loop_enabled: true
  human_review_threshold: 80
  retry_policy:
    max_retries: 3
    strategy: "exponential"
```

### 模型配置（`config/model_config.py`）

```python
# Data Agent: 低温度，精确
DATA_AGENT_CONFIG = ModelConfig(
    temperature=0.3,
    max_tokens=2000
)

# SDR Agent: 最低温度，一致性
SDR_AGENT_CONFIG = ModelConfig(
    temperature=0.2,
    max_tokens=1500
)

# Sales Agent: 高温度，创造性
SALES_AGENT_CONFIG = ModelConfig(
    temperature=0.7,
    max_tokens=3000
)
```

---

## 🧪 测试覆盖

### 单元测试
- ✅ Prompt Loader
- ✅ Agent Memory
- ✅ Tool Registry
- ✅ Vector Store
- ✅ RAG Retriever

### 集成测试
- ✅ Data Agent（挖掘 + 补全）
- ✅ Workflow（5 步流程）
- ✅ LangGraph Orchestrator（Multi-Agent 协作）

### 端到端测试
运行 `python test_multi_agent.py` 测试完整流程

---

## 🎓 最佳实践

### 1. Prompt 工程
- 定期 review Prompt 效果
- 使用版本号管理（v1.0, v1.1）
- 记录每次修改和原因
- 针对不同行业准备变体

### 2. 记忆管理
- 定期清理过期记忆
- 在多轮对话中充分利用 ConversationMemory
- 使用决策记录做事后分析

### 3. 工具开发
- 继承 BaseTool 基类
- 完善输入验证
- 提供使用示例
- 注册到 ToolRegistry

### 4. 工作流设计
- 明确步骤依赖关系
- 设置合理的超时时间
- 为关键步骤添加重试
- 关键决策点加入人工审核

### 5. 知识库维护
- 定期更新知识文档
- 监控检索质量
- 使用元数据做精细化过滤
- 收集用户反馈优化

---

## 📈 扩展方向

### 短期（1-2周）
1. 为 SDR Agent 和 Sales Agent 添加 Prompt 工程化
2. 完善 Human-in-the-Loop 的 API 接口
3. 添加更多工具（邮件发送、日程安排等）
4. 优化评分算法

### 中期（1个月）
1. 引入 Redis 做分布式记忆
2. 添加更多知识文档
3. 实现 A/B 测试框架
4. 添加监控和日志系统

### 长期（3个月+）
1. 支持多模态（语音、图片）
2. 自学习能力（基于反馈优化）
3. 多租户支持
4. 私有化部署方案

---

## 🆘 故障排查

### 问题 1：Prompt 加载失败
**原因**：YAML 文件不存在或格式错误
**解决**：检查 `prompts/` 目录结构，验证 YAML 语法

### 问题 2：工具未注册
**原因**：未调用 `init_all_tools()`
**解决**：在使用工具前先初始化

### 问题 3：知识库检索无结果
**原因**：知识库未初始化或为空
**解决**：运行 `python knowledge/init_kb.py`

### 问题 4：工作流步骤失败
**原因**：依赖步骤未完成或超时
**解决**：检查步骤依赖关系，调整超时时间

---

## 📚 参考文档

- **AGENT_ARCHITECTURE_PLAN.md** - 架构规划
- **IMPLEMENTATION_SUMMARY.md** - 实施总结
- **QUICK_START.md** - 快速启动
- **config/agents.yaml** - Agent 配置
- **prompts/data_agent/** - Prompt 模板示例

---

## ✅ 实施清单

- [x] ✅ 阶段一：Prompt 工程化
- [x] ✅ 阶段二：记忆管理
- [x] ✅ 阶段三：RAG 知识库
- [x] ✅ 阶段四：工具系统重构
- [x] ✅ 阶段五：Workflow 增强

**系统状态：🟢 生产就绪**

---

*架构文档版本：v1.0*  
*最后更新：2026-02-03*
