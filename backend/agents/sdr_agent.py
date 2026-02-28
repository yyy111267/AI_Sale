"""SDR Agent - 筛选与评分（工程化版本）"""
from typing import Dict, Any, Optional, List
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    from langchain.chat_models import ChatOpenAI
try:
    from langchain.prompts import ChatPromptTemplate
    from langchain.schema import HumanMessage, SystemMessage
except ImportError:
    from langchain.prompts import ChatPromptTemplate
    from langchain_core.messages import HumanMessage, SystemMessage
from prompts.prompt_loader import get_prompt_loader
from memory.agent_memory import AgentMemory
from tools.tool_registry import get_tool_registry
from app_config import settings
import json


class SDRAgent:
    """SDR Agent负责线索的智能评分和筛选"""
    
    def __init__(self):
        # 加载 Prompts
        self.prompt_loader = get_prompt_loader()
        self.system_prompt = self.prompt_loader.get_system_prompt('sdr_agent')
        
        # 初始化记忆管理
        self.memory = AgentMemory(agent_name='SDRAgent', max_history=20)
        
        # 初始化工具注册表
        self.tool_registry = get_tool_registry()
        
        # 获取模型参数
        params = self.prompt_loader.get_parameters('sdr_agent')
        
        # 初始化LLM
        self.llm = ChatOpenAI(
            model=settings.DEEPSEEK_MODEL,
            openai_api_key=settings.DEEPSEEK_API_KEY,
            openai_api_base=settings.DEEPSEEK_BASE_URL,
            temperature=params.get('temperature', 0.2),
            max_tokens=params.get('max_tokens', 1500)
        )
    
    def load_customer_data(self, customer_id: int, db) -> Optional[Dict[str, Any]]:
        """加载客户数据（使用工具注册表）"""
        get_customer_tool = self.tool_registry.get_tool('get_customer')
        if not get_customer_tool:
            # Fallback to old method
            from mcp_tools.crm_tools import get_customer
            return get_customer.invoke({"customer_id": customer_id, "db": db})
        
        tool_output = get_customer_tool.execute(customer_id=customer_id)
        if tool_output.success:
            return tool_output.data
        return None
    
    def calculate_firmographics_score(self, customer_data: Dict[str, Any]) -> int:
        """计算企业画像分（0-30分）"""
        score = 0
        
        # 行业匹配度（10分）
        if customer_data.get("industry"):
            score += 10
        
        # 规模（10分）
        size = customer_data.get("size", "")
        if "1000+" in size:
            score += 10
        elif "200-500" in size or "500-1000" in size:
            score += 7
        elif "50-200" in size:
            score += 5
        else:
            score += 3
        
        # 融资阶段（10分）
        financing = customer_data.get("financing", "")
        if "IPO" in financing or "已上市" in financing:
            score += 10
        elif "Series C" in financing or "Series B" in financing or "C轮" in financing or "B轮" in financing:
            score += 8
        elif "Series A" in financing or "A轮" in financing:
            score += 6
        elif "Angel" in financing or "天使" in financing:
            score += 4
        
        # 记录决策
        self.memory.add_decision(
            decision_id='firmographics_scoring',
            reason=f"企业画像评分：行业{'有' if customer_data.get('industry') else '无'}，规模{size}，融资{financing}",
            confidence=0.9
        )
        
        return min(score, 30)
    
    def analyze_behavioral_intent(self, customer_data: Dict[str, Any], conversations: List[Dict[str, Any]]) -> int:
        """分析行为意图（0-40分）"""
        score = 0
        
        # 基础分（10分）
        score += 10
        
        # 对话数量（10分）
        if len(conversations) > 5:
            score += 10
        elif len(conversations) > 2:
            score += 6
        elif len(conversations) > 0:
            score += 3
        
        # 积极情绪（10分）
        positive_count = sum(1 for c in conversations if c.get("sentiment") == "positive")
        if positive_count > 2:
            score += 10
        elif positive_count > 0:
            score += 5
        
        # 需求表达（10分）- 通过LLM分析
        if conversations:
            recent_content = " ".join([c.get("content", "")[:100] for c in conversations[-3:]])
            if any(keyword in recent_content for keyword in ["需要", "考虑", "预算", "方案", "报价"]):
                score += 10
        
        return min(score, 40)
    
    def evaluate_authority(self, customer_data: Dict[str, Any]) -> int:
        """评估决策人参与度（0-30分）"""
        score = 0
        
        contacts = customer_data.get("contacts", [])
        if not contacts:
            return 5  # 基础分
        
        # 检查是否有决策人
        decision_makers = [c for c in contacts if c.get("is_decision_maker")]
        if decision_makers:
            score += 20
        
        # 检查职位层级
        high_level_positions = ["总", "CEO", "CTO", "总监", "VP", "副总"]
        for contact in contacts:
            position = contact.get("position", "")
            if any(title in position for title in high_level_positions):
                score += 10
                break
        
        return min(score, 30)
    
    def generate_recommendation(self, customer_data: Dict[str, Any], conversations: List[Dict[str, Any]], 
                               firmographics_score: int, behavioral_score: int, authority_score: int) -> Dict[str, Any]:
        """生成建议和摘要（使用 Prompt 模板）"""
        total_score = firmographics_score + behavioral_score + authority_score
        
        # 使用 PromptLoader 加载模板
        user_message = self.prompt_loader.get_template(
            'sdr_agent',
            'scoring_prompt',
            customer_name=customer_data.get('name', ''),
            industry=customer_data.get('industry', ''),
            size=customer_data.get('size', ''),
            financing=customer_data.get('financing', ''),
            business_info=json.dumps(customer_data.get('profile', {}).get('business_info', {}), ensure_ascii=False),
            risk_info=json.dumps(customer_data.get('profile', {}).get('risk_info', {}), ensure_ascii=False)
        )
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_message)
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        
        try:
            result = json.loads(response.content)
            result["ai_score"] = total_score  # 确保使用计算出的分数
            result["breakdown"] = {
                "firmographics": firmographics_score,
                "behavioral_intent": behavioral_score,
                "stakeholder_authority": authority_score
            }
            
            # 记录操作
            self.memory.add_action(
                action_type='generate_recommendation',
                input_data={
                    'customer': customer_data.get('name'),
                    'scores': result["breakdown"]
                },
                output_data=result
            )
            
            return result
        except Exception as e:
            # 如果LLM解析失败，使用规则生成
            if total_score >= 80:
                recommendation = "assign_to_ae"
            elif total_score >= 50:
                recommendation = "follow_up"
            else:
                recommendation = "nurture"
            
            result = {
                "ai_score": total_score,
                "breakdown": {
                    "firmographics": firmographics_score,
                    "behavioral_intent": behavioral_score,
                    "stakeholder_authority": authority_score
                },
                "rationale": f"企业画像{firmographics_score}分，行为意图{behavioral_score}分，决策人参与度{authority_score}分",
                "recommendation": recommendation,
                "summary": f"该线索总评{total_score}分，建议{'分配给AE' if total_score >= 80 else 'SDR跟进' if total_score >= 50 else '进入培育池'}。"
            }
            
            # 记录操作
            self.memory.add_action(
                action_type='generate_recommendation',
                input_data={'customer': customer_data.get('name')},
                output_data=result,
                metadata={'error': str(e), 'fallback': True}
            )
            
            return result
    
    def score_customer(self, customer_id: int, db) -> Dict[str, Any]:
        """对客户进行评分"""
        # 加载客户数据
        customer_data = self.load_customer_data(customer_id, db)
        if not customer_data:
            return {"error": "Customer not found"}
        
        # 获取对话历史
        get_conv_tool = self.tool_registry.get_tool('get_conversations')
        if get_conv_tool:
            conv_output = get_conv_tool.execute(customer_id=customer_id, limit=20)
            conversations = conv_output.data if conv_output.success else []
        else:
            # Fallback
            from mcp_tools.crm_tools import get_conversations
            conversations = get_conversations.invoke({"customer_id": customer_id, "db": db, "limit": 20})
        
        # 计算各项分数
        firmographics_score = self.calculate_firmographics_score(customer_data)
        behavioral_score = self.analyze_behavioral_intent(customer_data, conversations)
        authority_score = self.evaluate_authority(customer_data)
        
        # 生成建议
        recommendation = self.generate_recommendation(
            customer_data, conversations,
            firmographics_score, behavioral_score, authority_score
        )
        
        return recommendation
    
    def calculate_score(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """计算评分（不需要数据库连接的版本）"""
        # 计算各项分数
        firmographics_score = self.calculate_firmographics_score(customer_data)
        
        # 简化的行为意图评分（无对话历史）
        behavioral_score = 20  # 基础分
        
        # 决策人参与度
        authority_score = self.evaluate_authority(customer_data)
        
        total_score = firmographics_score + behavioral_score + authority_score
        
        # 生成建议
        if total_score >= 80:
            recommendation = "assign_to_ae"
        elif total_score >= 50:
            recommendation = "follow_up"
        else:
            recommendation = "nurture"
        
        result = {
            "total_score": total_score,
            "breakdown": {
                "firmographics": firmographics_score,
                "behavioral_intent": behavioral_score,
                "stakeholder_authority": authority_score
            },
            "recommendation": recommendation,
            "reasoning": f"企业画像{firmographics_score}分，行为意图{behavioral_score}分，决策人参与度{authority_score}分",
            "next_steps": [
                "进一步了解客户需求" if total_score < 80 else "立即分配给AE跟进",
                "补充决策人信息" if authority_score < 20 else "确认预算和时间线"
            ]
        }
        
        # 记录操作
        self.memory.add_action(
            action_type='calculate_score',
            input_data={'customer': customer_data.get('name', '')},
            output_data=result
        )
        
        return result
