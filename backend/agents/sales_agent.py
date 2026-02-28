"""Sales Agent - 销售辅助（工程化版本）"""
from typing import Dict, Any, List, Optional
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
from memory.conversation_memory import ConversationMemory
from memory.agent_memory import AgentMemory
from knowledge.vector_store import VectorStore
from knowledge.rag_retriever import RAGRetriever
from tools.tool_registry import get_tool_registry
from models import KnowledgeBase
from sqlalchemy.orm import Session
from app_config import settings
import json
import re


class SalesAgent:
    """Sales Agent负责在销售沟通过程中提供智能辅助"""
    
    def __init__(self):
        # 加载 Prompts
        self.prompt_loader = get_prompt_loader()
        self.system_prompt = self.prompt_loader.get_system_prompt('sales_agent')
        
        # 初始化记忆管理
        self.agent_memory = AgentMemory(agent_name='SalesAgent', max_history=20)
        self.conversation_memories: Dict[str, ConversationMemory] = {}
        
        # 初始化 RAG 知识库
        try:
            self.vector_store = VectorStore(collection_name="crm_knowledge")
            self.rag_retriever = RAGRetriever(self.vector_store)
        except Exception as e:
            print(f"⚠️  RAG 知识库初始化失败: {e}")
            self.vector_store = None
            self.rag_retriever = None
        
        # 初始化工具注册表
        self.tool_registry = get_tool_registry()
        
        # 获取模型参数
        params = self.prompt_loader.get_parameters('sales_agent')
        
        # 初始化LLM
        self.llm = ChatOpenAI(
            model=settings.DEEPSEEK_MODEL,
            openai_api_key=settings.DEEPSEEK_API_KEY,
            openai_api_base=settings.DEEPSEEK_BASE_URL,
            temperature=params.get('temperature', 0.7),
            max_tokens=params.get('max_tokens', 3000)
        )
    
    def get_conversation_memory(self, session_id: str) -> ConversationMemory:
        """获取或创建会话记忆"""
        if session_id not in self.conversation_memories:
            self.conversation_memories[session_id] = ConversationMemory(
                session_id=session_id,
                max_turns=20
            )
        return self.conversation_memories[session_id]
    
    def search_knowledge_base_rag(self, query: str, category: Optional[str] = None, top_k: int = 3) -> List[Dict[str, Any]]:
        """使用 RAG 搜索知识库"""
        if not self.rag_retriever:
            return []
        
        try:
            # 根据类别选择不同的检索方法
            if category == "objection_handling":
                # 检索异议处理话术
                results = self.rag_retriever.retrieve_sales_script(
                    scenario="异议处理",
                    objection=query,
                    top_k=top_k
                )
            elif category == "product_intro":
                # 检索产品信息
                results = self.rag_retriever.retrieve_product_info(
                    query=query,
                    top_k=top_k
                )
            else:
                # 通用检索
                results = self.rag_retriever.retrieve(
                    query=query,
                    top_k=top_k
                )
            
            return results
        except Exception as e:
            print(f"⚠️  RAG 检索失败: {e}")
            return []
    
    def search_knowledge_base(self, category: str, keywords: List[str], db: Session) -> List[Dict[str, Any]]:
        """搜索知识库（Fallback 方法）"""
        query = db.query(KnowledgeBase)
        
        if category:
            query = query.filter(KnowledgeBase.category == category)
        
        all_knowledge = query.all()
        
        # 简单的关键词匹配
        matched = []
        for kb in all_knowledge:
            content_lower = (kb.title + " " + kb.content).lower()
            if any(keyword.lower() in content_lower for keyword in keywords):
                matched.append({
                    "id": kb.id,
                    "category": kb.category,
                    "title": kb.title,
                    "content": kb.content,
                    "tags": json.loads(kb.tags) if kb.tags else []
                })
        
        return matched[:5]  # 返回前5个匹配结果
    
    def analyze_sentiment(self, content: str) -> str:
        """分析情绪"""
        # 简单的关键词匹配（也可以使用LLM）
        positive_keywords = ["好", "不错", "满意", "可以", "同意", "感兴趣"]
        negative_keywords = ["贵", "贵了", "不行", "不考虑", "不需要", "再看看"]
        
        content_lower = content.lower()
        
        positive_count = sum(1 for kw in positive_keywords if kw in content_lower)
        negative_count = sum(1 for kw in negative_keywords if kw in content_lower)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"
    
    def identify_intent_objection(self, content: str) -> Dict[str, Any]:
        """识别意图和异议（使用 Prompt 模板）"""
        # 记录到记忆
        self.agent_memory.add_action(
            action_type='identify_intent',
            input_data={'content': content[:100]},
            output_data={}
        )
        
        # 简化版：直接使用规则匹配（LLM 版本可以后续添加）
        intent = "其他"
        objection_type = None
        keywords = []
        
        if any(kw in content for kw in ["价格", "多少钱", "贵", "便宜"]):
            intent = "询问价格"
            objection_type = "price"
            keywords = ["价格", "成本"]
        elif any(kw in content for kw in ["竞品", "竞争对手", "XX公司", "对比"]):
            intent = "提出异议"
            objection_type = "competitor"
            keywords = ["竞品", "对比"]
        elif any(kw in content for kw in ["功能", "特性", "能做什么", "有什么"]):
            intent = "询问功能"
            keywords = ["功能", "特性"]
        elif any(kw in content for kw in ["考虑", "想要", "需要"]):
            intent = "表达需求"
            keywords = ["需求"]
        
        return {
            "intent": intent,
            "objection_type": objection_type,
            "keywords": keywords
        }
    
    def identify_intent_objection_llm(self, content: str) -> Dict[str, Any]:
        """识别意图和异议（使用 LLM）"""
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"""请分析以下客户消息，识别意图和异议：

客户消息：{content}

请返回JSON格式：
{{
  "intent": "询问价格" 或 "询问功能" 或 "提出异议" 等,
  "objection_type": "price" 或 "competitor" 或 "need" 或 null,
  "keywords": ["关键词1", "关键词2"]
}}

只返回JSON，不要其他文字。""")
        ])
        
        try:
            response = self.llm.invoke(prompt.format_messages())
            result = json.loads(response.content)
            return result
        except:
            # 简单规则匹配
            intent = "其他"
            objection_type = None
            
            if any(kw in content for kw in ["价格", "多少钱", "贵"]):
                intent = "询问价格"
                objection_type = "price"
            elif any(kw in content for kw in ["竞品", "竞争对手", "XX公司"]):
                intent = "提出异议"
                objection_type = "competitor"
            elif any(kw in content for kw in ["功能", "特性", "能做什么"]):
                intent = "询问功能"
            
            return {
                "intent": intent,
                "objection_type": objection_type,
                "keywords": []
            }
    
    def predict_win_rate(self, customer_data: Dict[str, Any], conversations: List[Dict[str, Any]]) -> float:
        """预测赢单率（基于BANT）"""
        # 基础赢单率
        base_rate = 0.3
        
        # Budget（预算）- 20%
        if any("预算" in c.get("content", "") or "价格" in c.get("content", "") for c in conversations[-5:]):
            base_rate += 0.2
        
        # Authority（权限）- 25%
        contacts = customer_data.get("contacts", [])
        if any(c.get("is_decision_maker") for c in contacts):
            base_rate += 0.25
        
        # Need（需求）- 30%
        need_keywords = ["需要", "想要", "考虑", "计划", "问题"]
        if any(kw in " ".join([c.get("content", "") for c in conversations[-5:]]) for kw in need_keywords):
            base_rate += 0.3
        
        # Timeline（时间）- 25%
        timeline_keywords = ["尽快", "这个月", "下个月", "时间", "什么时候"]
        if any(kw in " ".join([c.get("content", "") for c in conversations[-5:]]) for kw in timeline_keywords):
            base_rate += 0.25
        
        # 情绪影响
        recent_sentiments = [c.get("sentiment", "neutral") for c in conversations[-3:]]
        positive_count = sum(1 for s in recent_sentiments if s == "positive")
        if positive_count >= 2:
            base_rate += 0.1
        
        return min(base_rate, 0.95)  # 最高95%
    
    def generate_suggestion(self, customer_id: int, conversation_content: str, context: Optional[str], db: Session) -> Dict[str, Any]:
        """生成销售建议（使用 RAG + Prompt 模板）"""
        # 获取客户数据
        get_customer_tool = self.tool_registry.get_tool('get_customer')
        if get_customer_tool:
            customer_output = get_customer_tool.execute(customer_id=customer_id)
            customer_data = customer_output.data if customer_output.success else None
        else:
            from mcp_tools.crm_tools import get_customer
            customer_data = get_customer.invoke({"customer_id": customer_id, "db": db})
        
        if not customer_data:
            return {"error": "Customer not found"}
        
        # 获取或创建会话记忆
        session_id = f"customer_{customer_id}"
        conv_memory = self.get_conversation_memory(session_id)
        
        # 添加新消息到记忆
        conv_memory.add_message(
            role='user',
            content=conversation_content,
            metadata={'customer_id': customer_id}
        )
        
        # 获取对话历史
        get_conv_tool = self.tool_registry.get_tool('get_conversations')
        if get_conv_tool:
            conv_output = get_conv_tool.execute(customer_id=customer_id, limit=10)
            conversations = conv_output.data if conv_output.success else []
        else:
            from mcp_tools.crm_tools import get_conversations
            conversations = get_conversations.invoke({"customer_id": customer_id, "db": db, "limit": 10})
        
        # 分析情绪
        sentiment = self.analyze_sentiment(conversation_content)
        
        # 识别意图和异议
        intent_data = self.identify_intent_objection(conversation_content)
        
        # 使用 RAG 搜索知识库
        knowledge_context = ""
        if intent_data.get("objection_type"):
            category_map = {
                "price": "objection_handling",
                "competitor": "competitor_comparison",
                "need": "product_intro"
            }
            category = category_map.get(intent_data["objection_type"], "")
            
            # 使用 RAG 检索
            rag_results = self.search_knowledge_base_rag(
                query=conversation_content,
                category=category,
                top_k=3
            )
            
            if rag_results:
                knowledge_context = self.rag_retriever.format_knowledge_for_llm(rag_results)
        
        # Fallback: 使用数据库知识库
        if not knowledge_context:
            keywords = intent_data.get("keywords", [])
            category = category if intent_data.get("objection_type") else ""
            knowledge_items = self.search_knowledge_base(category, keywords + [conversation_content[:50]], db)
            if knowledge_items:
                knowledge_context = knowledge_items[0]["content"]
        
        # 生成推荐话术
        suggested_response = ""
        if knowledge_context:
            # 使用 Prompt 模板生成
            user_message = self.prompt_loader.get_template(
                'sales_agent',
                'conversation_analysis',
                customer_name=customer_data.get('name', ''),
                industry=customer_data.get('industry', ''),
                current_stage=customer_data.get('current_stage', ''),
                conversation_content=conversation_content,
                knowledge_context=knowledge_context
            )
            
            prompt = ChatPromptTemplate.from_messages([
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=user_message)
            ])
            
            try:
                response = self.llm.invoke(prompt.format_messages())
                # 尝试解析 JSON 响应
                try:
                    result = json.loads(response.content)
                    suggested_response = result.get("suggested_response", response.content.strip())
                except:
                    suggested_response = response.content.strip()
            except Exception as e:
                suggested_response = "感谢您的关注，我们可以进一步沟通您的具体需求。"
                self.agent_memory.add_action(
                    action_type='generate_suggestion',
                    input_data={'conversation': conversation_content[:50]},
                    output_data={'suggested_response': suggested_response},
                    metadata={'error': str(e), 'fallback': True}
                )
        else:
            # 无知识库内容时的默认回复
            suggested_response = "感谢您的关注，我们可以进一步沟通您的具体需求。"
        
        # 添加回复到会话记忆
        conv_memory.add_message(
            role='assistant',
            content=suggested_response
        )
        
        # 预测赢单率
        win_rate = self.predict_win_rate(customer_data, conversations)
        
        # 生成风险预警
        risk_alerts = []
        if intent_data.get("objection_type") == "competitor":
            risk_alerts.append("客户提到竞品，需要强化差异化优势")
        if sentiment == "negative":
            risk_alerts.append("客户情绪较为消极，需要及时跟进")
        if win_rate < 0.5:
            risk_alerts.append("赢单率较低，建议加强需求挖掘")
        
        result = {
            "suggested_response": suggested_response,
            "sentiment": sentiment,
            "win_rate": round(win_rate, 2),
            "risk_alerts": risk_alerts,
            "intent": intent_data.get("intent", ""),
            "objection_type": intent_data.get("objection_type")
        }
        
        # 记录操作
        self.agent_memory.add_action(
            action_type='generate_suggestion',
            input_data={
                'customer': customer_data.get('name'),
                'conversation': conversation_content[:50]
            },
            output_data=result
        )
        
        return result
    
    def generate_sales_strategy(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成销售策略（简化版，不需要数据库）"""
        # 基于客户信息生成策略
        ai_score = customer_data.get('ai_score', 50)
        industry = customer_data.get('industry', '')
        
        # 使用 RAG 检索相关策略
        strategy_context = ""
        if self.rag_retriever:
            query = f"{industry} 销售策略"
            rag_results = self.rag_retriever.retrieve(query=query, top_k=2)
            if rag_results:
                strategy_context = self.rag_retriever.format_knowledge_for_llm(rag_results)
        
        # 生成策略建议
        if ai_score >= 80:
            approach = "aggressive"
            recommendations = [
                "立即安排产品演示",
                "准备详细的ROI分析",
                "邀请决策人参与会议"
            ]
        elif ai_score >= 60:
            approach = "moderate"
            recommendations = [
                "进一步了解具体需求",
                "分享成功案例",
                "建立多点联系"
            ]
        else:
            approach = "nurture"
            recommendations = [
                "定期发送行业洞察",
                "邀请参加线上活动",
                "建立长期关系"
            ]
        
        result = {
            "approach": approach,
            "recommendations": recommendations,
            "strategy_context": strategy_context,
            "next_steps": recommendations[:2]
        }
        
        # 记录操作
        self.agent_memory.add_action(
            action_type='generate_strategy',
            input_data={'customer': customer_data.get('name', ''), 'score': ai_score},
            output_data=result
        )
        
        return result
