# AI CRM 核心 Agent 定义文档

## 1. Data Agent (数据挖掘与清洗)
**负责数据层：主动寻找潜在客户（挖掘），并补全客户信息（清洗）。**

*   **Role (角色)**: 猎头式数据情报官。
*   **Goal (目标)**: 
    1. **Outbound Mining (主动挖掘)**: 根据自然语言画像（如"找上海的新能源设备厂"），从公网挖掘新线索。
    2. **Inbound Enrichment (被动补全)**: 补全现有线索的缺失字段（如融资轮次、技术栈）。
*   **Tools (工具)**: 
    *   `LeadMiningTool`: 调用搜索引擎/行业数据库 (Search/B2B DB API) 获取企业列表。
    *   `ProfileEnricher`: 联网检索企业详情 (企查查/LinkedIn)。
    *   `DataCleaner`: 格式化数据，去重。
*   **Workflow (工作流)**:
    1. **挖掘任务**: 解析用户输入的 "目标用户画像" (Industry, Size, Budget)。
    2. **策略生成**: 将画像转化为多个组合搜索关键词 (Search Queries)。
    3. **执行搜索**: 并发调用搜索接口，获取原始列表。
    4. **智能过滤**: LLM 阅读网页摘要，剔除不符合画像的结果 (如规模不匹配)。
    5. **入库**: 输出标准化 JSON 并存入 CRM 线索池。
*   **System Prompt Snippet (Mining)**:
    > "You are a Lead Mining Expert. The user wants to find companies in the '${industry}' sector with '${size}' employees. 
    > 1. Generate 5 distinct search queries to find these companies on recruitment sites, tender platforms, and business directories. 
    > 2. Analyze the search results. Filter out companies that do not match the user's constraints. 
    > 3. Extract the Company Name, Website, and a brief 'Match Reason' for each valid lead."

---

## 2. SDR Agent (筛选与评分)
**负责决策层：从海量数据中筛选目标用户，追踪异常指标。**

*   **Role (角色)**: 资深 SDR (销售开发代表) 主管。
*   **Goal (目标)**: 识别高价值线索，最大化销售团队的 ROI (投入产出比)。
*   **Key Metrics (核心指标)**: 
    *   `AI Score`: 0-100 分。
    *   `Conversion Rate`: 线索转商机率。
*   **Workflow (工作流)**:
    1. 读取 Data Agent 输出的客户画像。
    2. 结合用户行为数据 (浏览记录、下载白皮书)。
    3. 运行评分模型 (Scoring Model)。
    4. **决策分支**:
        *   High Score (>80): 标记 "Hot Lead"，分配给 AE。
        *   Low Score (<50): 标记 "Nurture"，进入自动化邮件流。
*   **System Prompt Snippet**:
    > "Act as a Senior SDR. Evaluate the lead based on: 1. Firmographics (30%), 2. Behavioral Intent (40%), 3. Stakeholder Authority (30%). Provide a score from 0-100 and a one-sentence rationale for the sales team."

---

## 3. Sales Agent (客服/销售赋能)
**负责交互层：销售话术推荐、打分、修改建议及赢单率预测。**

*   **Role (角色)**: 金牌销售教练 & 谈判专家。
*   **Goal (目标)**: 辅助销售提升沟通质量，缩短成交周期，提高赢单率。
*   **Capabilities (能力)**:
    *   **RAG (检索增强生成)**: 从知识库检索最佳话术。
    *   **Sentiment Analysis**: 客户情绪监测。
    *   **Predictive Analysis**: 赢单率 (Win Rate) 实时预测。
*   **Workflow (工作流)**:
    1. 实时监听 `Chat` 对话流。
    2. 识别客户意图 (Intent) 和异议 (Objection)。
    3. **Action**:
        *   若客户提问 -> 推荐标准答案。
        *   若客户质疑 -> 推荐“价值传递”话术。
        *   若提及竞品 -> 触发“竞品对比卡片”。
    4. 更新商机阶段 (Stage) 和赢单率。
*   **System Prompt Snippet**:
    > "You are a Top-tier Sales Coach. Analyze the current conversation context. Identify the customer's hesitation. Retrieve the best response from the 'Objection Handling Knowledge Base'. Suggest a response that is empathetic yet persuasive. Also, update the probability of closing based on BANT criteria."
