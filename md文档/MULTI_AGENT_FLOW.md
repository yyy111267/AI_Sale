# AI CRM Multi-Agent 业务流程图设计方案

## 1. 流程图概览
这张图展示了从**线索获取**到**商机成交**的全过程，重点突出了 **Data Agent**、**SDR Agent** 和 **Sales Agent** 三个智能体是如何赋能销售流程的。

## 2. Mermaid 流程图代码
你可以将以下代码复制到 [Mermaid Live Editor](https://mermaid.live/) 查看效果，或者作为 ProcessOn 绘图的参考。

```mermaid
graph TD
    %% 定义样式
    classDef human fill:#e1f5fe,stroke:#01579b,stroke-width:2px;
    classDef agent fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,stroke-dasharray: 5 5;
    classDef system fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px;
    
    %% 泳道：业务人员 (SDR/AE)
    subgraph User_Layer [👤 业务人员 (SDR/AE)]
        direction TB
        SDR_Check[SDR 查看清洗视图]:::human
        SDR_Action[SDR 确认转化/跟进]:::human
        AE_Chat[AE 进行客户沟通]:::human
        AE_Close[AE 推进成交/关闭]:::human
    end

    %% 泳道：AI Agent 层 (核心卖点)
    subgraph Agent_Layer [🤖 AI Agent 协作层]
        direction TB
        
        %% Agent 1: 数据获取与清洗
        Data_Agent((Data Agent\n数据清洗与打标)):::agent
        
        %% Agent 2: 筛选与评分
        SDR_Agent((SDR Agent\n评分与分发)):::agent
        
        %% Agent 3: 销售辅助
        Sales_Agent((Sales Agent\n话术推荐 & 预测)):::agent
    end

    %% 泳道：数据/系统层
    subgraph System_Layer [💾 数据与知识库]
        direction TB
        Raw_Data[(原始线索池)]:::system
        CRM_DB[(CRM 核心数据库)]:::system
        Knowledge_Base[(销售知识库\n话术/案例)]:::system
    end

    %% 流程逻辑
    
    %% 1. 线索阶段
    Raw_Data -->|1. 获取新线索| Data_Agent
    Data_Agent -->|2. 自动补全信息/打标签| CRM_DB
    CRM_DB -->|3. 触发评分任务| SDR_Agent
    SDR_Agent -->|4. 计算 AI Score (0-100)| CRM_DB
    
    %% 判定逻辑
    SDR_Agent -- Score > 80 --> High_Value{高意向线索?}
    High_Value -- Yes --> SDR_Check
    High_Value -- No (进入培育池) --> Auto_Nurture[自动邮件培育]:::system
    
    %% 2. 清洗与转化
    SDR_Check -->|5. 依据 AI 建议判断| SDR_Action
    SDR_Action -->|6. 转化为商机 (L4 -> O1)| CRM_DB
    
    %% 3. 商机跟进
    CRM_DB -->|7. 商机分配| AE_Chat
    AE_Chat <-->|8. 实时聊天交互| Sales_Agent
    
    %% Sales Agent 的内部循环
    Knowledge_Base -.->|检索话术| Sales_Agent
    Sales_Agent -->|9. 推荐话术/风险预警| AE_Chat
    Sales_Agent -->|10. 实时更新赢单率 (Win Rate)| CRM_DB
    
    %% 4. 成交
    AE_Chat -->|11. 依据赢单率重点突破| AE_Close
    AE_Close -->|12. 标记成交 (Win)| CRM_DB
    
    %% 补充连线
    Data_Agent -.->|引用| Knowledge_Base
```

## 3. 详细步骤解析 (面试话术)

### 阶段一：数据获取与清洗 (Data & SDR Agent)
*   **输入**：`Raw Data`（来自官网表单、活动留资等原始线索）。
*   **Agent 动作**：
    *   **Data Agent**：自动补全企业信息（如从企查查补全行业、规模），打上初步标签（如“资料完整度”）。
    *   **SDR Agent**：基于模型对线索进行 `AI Score` 评分（对应原型中的 92分、85分）。
*   **价值**：**“将 SDR 的精力聚焦在 Top 20% 的高价值线索上。”**

### 阶段二：商机跟进与辅助 (Sales Agent)
*   **场景**：AE 在 `Chat` 界面与客户沟通。
*   **Agent 动作**：
    *   **监听与检索**：Sales Agent 实时分析聊天内容，从 `Knowledge Base` 中检索最佳回复。
    *   **话术推荐**：在侧边栏推送“AI 建议”（对应 Chat 原型中的功能）。
    *   **动态预测**：根据沟通的正向/负向情绪，实时调整 `Win Rate`（赢单率，对应 AE 视图中的 60% -> 90%）。
*   **价值**：**“让初级销售也能具备金牌销售的沟通能力，缩短成单周期。”**

### 阶段三：决策与成交
*   **输出**：CRM 数据库更新，生成报表。
*   **价值**：管理层基于 AI 预测值（Forecast）进行更准确的业绩预估。

## 4. 绘图建议 (ProcessOn / Visio)

如果你要自己画图，请遵循以下美学原则以增加“含金量”：

1.  **颜色区分**：
    *   **AI 部分**用**紫色/渐变色**（科技感），作为视觉中心。
    *   **人工部分**用**蓝色/灰色**（稳重）。
    *   **数据部分**用**绿色/橙色**（资产感）。
2.  **图标使用**：
    *   Agent 节点旁边加上“机器人”或“魔法棒”图标。
    *   数据库使用标准的圆柱体图标。
3.  **关键指标标注**：
    *   在连线上可以标注关键指标，例如在“推荐话术”旁边标注 *“采纳率 60%”*，在“评分”旁边标注 *“准确率 85%”*。这能体现你的数据思维。
