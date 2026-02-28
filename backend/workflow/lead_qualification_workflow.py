"""线索资质审核工作流 - Data Agent + SDR Agent 协作"""
from typing import Dict, Any
from workflow.base_workflow import BaseWorkflow, WorkflowState, StepStatus
from workflow.retry_policy import RetryPolicy, RetryStrategy
from workflow.human_feedback import get_feedback_handler, FeedbackType


class LeadQualificationWorkflow(BaseWorkflow):
    """线索资质审核工作流
    
    工作流程：
    1. Data Agent 挖掘线索
    2. Data Agent 补全数据
    3. SDR Agent 评分
    4. 人工审核（高分线索）
    5. 分配给销售
    """
    
    def __init__(self, workflow_id: str, data_agent, sdr_agent):
        """
        初始化工作流
        
        Args:
            workflow_id: 工作流ID
            data_agent: DataAgent 实例
            sdr_agent: SDRAgent 实例
        """
        self.data_agent = data_agent
        self.sdr_agent = sdr_agent
        self.retry_policy = RetryPolicy(
            max_retries=3,
            strategy=RetryStrategy.EXPONENTIAL
        )
        self.feedback_handler = get_feedback_handler()
        
        super().__init__(workflow_id)
    
    def _initialize_steps(self):
        """初始化工作流步骤"""
        # 步骤1：挖掘线索
        self.add_step(
            name="mine_leads",
            description="使用 Data Agent 挖掘潜在客户线索",
            handler=self._handle_mine_leads
        )
        
        # 步骤2：补全数据
        self.add_step(
            name="enrich_leads",
            description="补全线索的详细信息",
            handler=self._handle_enrich_leads,
            depends_on=["mine_leads"]
        )
        
        # 步骤3：评分
        self.add_step(
            name="score_leads",
            description="使用 SDR Agent 对线索进行评分",
            handler=self._handle_score_leads,
            depends_on=["enrich_leads"]
        )
        
        # 步骤4：人工审核
        self.add_step(
            name="human_review",
            description="高分线索需要人工审核",
            handler=self._handle_human_review,
            depends_on=["score_leads"]
        )
        
        # 步骤5：分配销售
        self.add_step(
            name="assign_sales",
            description="将审核通过的线索分配给销售",
            handler=self._handle_assign_sales,
            depends_on=["human_review"]
        )
    
    def _handle_mine_leads(self, state: WorkflowState, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理线索挖掘步骤"""
        query = input_data.get("query", "")
        filters = input_data.get("filters", {})
        
        print(f"🔍 正在挖掘线索: {query}")
        
        # 使用重试策略执行
        leads = self.retry_policy.execute_with_retry(
            self.data_agent.execute_mining,
            query=query,
            filters=filters
        )
        
        print(f"✅ 挖掘到 {len(leads)} 条线索")
        
        return {
            "leads": leads,
            "count": len(leads)
        }
    
    def _handle_enrich_leads(self, state: WorkflowState, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理数据补全步骤"""
        # 从上一步获取线索
        mine_result = state.data.get("mine_leads", {})
        leads = mine_result.get("leads", [])
        
        print(f"📊 正在补全 {len(leads)} 条线索数据...")
        
        enriched_leads = []
        for lead in leads:
            try:
                enriched = self.data_agent.enrich_data(lead.get("name", ""))
                enriched_leads.append(enriched)
            except Exception as e:
                print(f"⚠️  补全失败 {lead.get('name')}: {e}")
                enriched_leads.append(lead)  # 保留原始数据
        
        print(f"✅ 数据补全完成")
        
        return {
            "leads": enriched_leads,
            "count": len(enriched_leads)
        }
    
    def _handle_score_leads(self, state: WorkflowState, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理评分步骤"""
        # 从上一步获取线索
        enrich_result = state.data.get("enrich_leads", {})
        leads = enrich_result.get("leads", [])
        
        print(f"🎯 正在评分 {len(leads)} 条线索...")
        
        scored_leads = []
        for lead in leads:
            try:
                # 创建临时客户对象用于评分
                customer_data = {
                    "name": lead.get("name", ""),
                    "industry": lead.get("industry", ""),
                    "size": lead.get("size", ""),
                    "financing": lead.get("financing", ""),
                    "profile": {
                        "business_info": lead.get("business_info", {}),
                        "risk_info": lead.get("risk_info", {})
                    }
                }
                
                # 调用 SDR Agent 评分
                score_result = self.sdr_agent.calculate_score(customer_data)
                
                # 合并评分结果
                lead["ai_score"] = score_result.get("total_score", 0)
                lead["score_breakdown"] = score_result.get("breakdown", {})
                lead["recommendation"] = score_result.get("recommendation", "")
                
                scored_leads.append(lead)
            
            except Exception as e:
                print(f"⚠️  评分失败 {lead.get('name')}: {e}")
                lead["ai_score"] = 0
                scored_leads.append(lead)
        
        # 按评分排序
        scored_leads.sort(key=lambda x: x.get("ai_score", 0), reverse=True)
        
        print(f"✅ 评分完成，平均分: {sum(l.get('ai_score', 0) for l in scored_leads) / len(scored_leads):.1f}")
        
        return {
            "leads": scored_leads,
            "high_score_count": sum(1 for l in scored_leads if l.get("ai_score", 0) >= 70)
        }
    
    def _handle_human_review(self, state: WorkflowState, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理人工审核步骤"""
        # 从上一步获取线索
        score_result = state.data.get("score_leads", {})
        leads = score_result.get("leads", [])
        
        # 筛选高分线索（需要人工审核）
        high_score_leads = [l for l in leads if l.get("ai_score", 0) >= 70]
        
        if not high_score_leads:
            print("ℹ️  没有需要人工审核的高分线索")
            return {"approved_leads": [], "rejected_leads": []}
        
        print(f"⏳ {len(high_score_leads)} 条高分线索需要人工审核...")
        
        # 请求人工反馈
        approved_leads = []
        rejected_leads = []
        
        for lead in high_score_leads:
            request_id = self.feedback_handler.request_feedback(
                workflow_id=self.workflow_id,
                step_name="human_review",
                feedback_type=FeedbackType.APPROVAL,
                prompt=f"是否批准线索: {lead.get('name')} (评分: {lead.get('ai_score')}分)?",
                options=["approve", "reject"],
                metadata={"lead": lead}
            )
            
            # 模拟：这里应该等待真实的人工反馈
            # 在实际应用中，工作流会暂停，等待反馈后再继续
            # 为了演示，我们自动批准高分线索
            if lead.get("ai_score", 0) >= 80:
                approved_leads.append(lead)
            else:
                # 这里应该等待人工决策
                approved_leads.append(lead)  # 临时自动批准
        
        return {
            "approved_leads": approved_leads,
            "rejected_leads": rejected_leads,
            "review_count": len(high_score_leads)
        }
    
    def _handle_assign_sales(self, state: WorkflowState, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理销售分配步骤"""
        # 从上一步获取审核通过的线索
        review_result = state.data.get("human_review", {})
        approved_leads = review_result.get("approved_leads", [])
        
        if not approved_leads:
            print("ℹ️  没有需要分配的线索")
            return {"assigned_count": 0}
        
        print(f"👥 正在分配 {len(approved_leads)} 条线索给销售...")
        
        # 简单的轮询分配策略
        sales_team = ["Alice", "Bob", "Charlie"]
        for i, lead in enumerate(approved_leads):
            lead["assigned_to"] = sales_team[i % len(sales_team)]
        
        print(f"✅ 分配完成")
        
        return {
            "assigned_leads": approved_leads,
            "assigned_count": len(approved_leads)
        }
    
    def execute_with_monitoring(self, initial_data: Dict[str, Any]) -> WorkflowState:
        """
        执行工作流并监控进度
        
        Args:
            initial_data: 初始数据
            
        Returns:
            工作流状态
        """
        print("\n" + "=" * 50)
        print(f"🚀 开始执行工作流: {self.workflow_id}")
        print("=" * 50)
        
        for step in self.steps:
            print(f"\n▶️  执行步骤: {step.name}")
            print(f"   {step.description}")
            
            try:
                # 准备输入数据
                if step.name == "mine_leads":
                    step_input = initial_data
                else:
                    step_input = step.input or {}
                
                # 执行步骤
                output = self.execute_step(step.name, step_input)
                
                # 存入状态
                self.state.data[step.name] = output
                
                print(f"   ✅ 步骤完成")
            
            except Exception as e:
                print(f"   ❌ 步骤失败: {e}")
                
                # 如果是关键步骤失败，中断工作流
                if step.name in ["mine_leads", "score_leads"]:
                    print(f"⛔ 关键步骤失败，工作流中断")
                    break
        
        # 打印最终报告
        self._print_final_report()
        
        return self.state
    
    def _print_final_report(self):
        """打印最终报告"""
        print("\n" + "=" * 50)
        print("📊 工作流执行报告")
        print("=" * 50)
        
        summary = self.get_status_summary()
        print(f"进度: {summary['progress']}")
        print(f"完成: {summary['completed']} 个步骤")
        print(f"失败: {summary['failed']} 个步骤")
        print(f"错误: {summary['errors']} 个")
        
        # 打印结果摘要
        if "assign_sales" in self.state.data:
            assign_result = self.state.data["assign_sales"]
            print(f"\n✅ 成功分配 {assign_result.get('assigned_count', 0)} 条线索")
        
        print("=" * 50)
