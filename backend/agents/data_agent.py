"""Data Agent - 数据挖掘与清洗"""
from typing import Dict, Any, List
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    # Fallback for older versions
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


class DataAgent:
    """Data Agent负责数据挖掘与清洗"""
    
    def __init__(self):
        # 加载 Prompts
        self.prompt_loader = get_prompt_loader()
        self.system_prompt = self.prompt_loader.get_system_prompt('data_agent')
        
        # 初始化记忆管理
        self.memory = AgentMemory(agent_name='DataAgent', max_history=20)
        
        # 初始化工具注册表
        self.tool_registry = get_tool_registry()
        
        # 获取模型参数
        params = self.prompt_loader.get_parameters('data_agent')
        
        # 初始化LLM（使用DeepSeek）
        self.llm = ChatOpenAI(
            model=settings.DEEPSEEK_MODEL,
            openai_api_key=settings.DEEPSEEK_API_KEY,
            openai_api_base=settings.DEEPSEEK_BASE_URL,
            temperature=params.get('temperature', 0.3),
            max_tokens=params.get('max_tokens', 2000)
        )
    
    def parse_query(self, query: str) -> Dict[str, Any]:
        """解析用户查询，提取画像参数"""
        # 使用 PromptLoader 加载模板
        user_message = self.prompt_loader.get_template(
            'data_agent',
            'query_parser',
            query=query
        )
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_message)
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        try:
            result = json.loads(response.content)
            return result
        except:
            # 如果解析失败，返回默认值
            return {
                "industry": "",
                "location": "",
                "size": "",
                "other_filters": {}
            }
    
    def generate_search_strategy(self, parsed_query: Dict[str, Any]) -> List[str]:
        """生成搜索策略和关键词"""
        # 使用 PromptLoader 加载模板
        user_message = self.prompt_loader.get_template(
            'data_agent',
            'search_strategy',
            parsed_query=json.dumps(parsed_query, ensure_ascii=False)
        )
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_message)
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        try:
            keywords = json.loads(response.content)
            result = keywords if isinstance(keywords, list) else [keywords]
            
            # 记录决策：为什么选择这些关键词
            self.memory.add_decision(
                decision_id='search_keywords',
                reason=f"基于画像 {parsed_query} 生成搜索关键词",
                alternatives=result,
                confidence=0.8
            )
            
            # 记录操作
            self.memory.add_action(
                action_type='generate_search_strategy',
                input_data=parsed_query,
                output_data=result
            )
            
            return result
        except:
            fallback_keywords = [parsed_query.get("industry", ""), parsed_query.get("location", "")]
            self.memory.add_action(
                action_type='generate_search_strategy',
                input_data=parsed_query,
                output_data=fallback_keywords,
                metadata={'error': 'JSON parsing failed', 'fallback': True}
            )
            return fallback_keywords
    
    def execute_mining(self, query: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """执行数据挖掘（使用工具注册表）"""
        # 解析查询
        parsed = self.parse_query(query)
        
        # 合并筛选条件
        if filters:
            parsed.update(filters)
        
        # 生成搜索关键词
        keywords = self.generate_search_strategy(parsed)
        
        # 获取搜索工具
        search_tool = self.tool_registry.get_tool('search_companies')
        if not search_tool:
            raise ValueError("search_companies 工具未注册")
        
        # 执行搜索
        all_results = []
        for keyword in keywords[:3]:  # 限制搜索数量
            tool_output = search_tool.execute(query=keyword, filters=parsed)
            if tool_output.success:
                all_results.extend(tool_output.data)
        
        # 去重
        seen_names = set()
        unique_results = []
        for result in all_results:
            if result["name"] not in seen_names:
                seen_names.add(result["name"])
                unique_results.append(result)
        
        return unique_results
    
    def enrich_data(self, company_name: str) -> Dict[str, Any]:
        """补全企业数据（使用工具注册表）"""
        # 获取信息补全工具
        enrich_tool = self.tool_registry.get_tool('enrich_company_info')
        if not enrich_tool:
            print("⚠️  enrich_company_info 工具未注册")
            return {"name": company_name}
        
        # 使用工具执行补全
        tool_output = enrich_tool.execute(company_name=company_name)
        if not tool_output.success:
            print(f"⚠️  数据补全失败: {tool_output.error}")
            return {"name": company_name}
        
        enriched = tool_output.data
        return {
            "name": enriched.get("name", company_name),
            "website": enriched.get("website", ""),
            "industry": enriched.get("industry", ""),
            "size": enriched.get("size", ""),
            "financing": enriched.get("financing", ""),
            "location": enriched.get("location", ""),
            "business_info": enriched.get("business_info", {}),
            "risk_info": enriched.get("risk_info", {})
        }
    
    def validate_output(self, data: Dict[str, Any]) -> bool:
        """验证输出格式"""
        required_fields = ["name"]
        return all(field in data for field in required_fields)
    
    def mine_leads(self, keyword: str) -> List[Dict[str, Any]]:
        """
        挖掘潜在客户线索（模拟版本）
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            包含5条K12教育机构数据的列表
        """
        # 模拟K12教育机构数据
        mock_leads = [
            {
                "name": "学而思国际教育科技（北京）有限公司",
                "website": "https://www.xueersi.com",
                "industry": "K12在线教育",
                "size": "1000+",
                "financing": "已上市",
                "status": "New Lead",
                "current_stage": "L1",
                "location": "北京市海淀区",
                "business_info": {
                    "founded_year": "2003",
                    "registered_capital": "5000万美元",
                    "legal_representative": "张邦鑫",
                    "business_scope": "在线教育、K12辅导、教育科技产品研发"
                },
                "contact_info": {
                    "phone": "010-12345678",
                    "email": "contact@xueersi.com",
                    "address": "北京市海淀区中关村大街"
                }
            },
            {
                "name": "猿辅导在线教育科技有限公司",
                "website": "https://www.yuanfudao.com",
                "industry": "K12在线教育",
                "size": "500-1000",
                "financing": "G轮",
                "status": "New Lead",
                "current_stage": "L1",
                "location": "北京市朝阳区",
                "business_info": {
                    "founded_year": "2012",
                    "registered_capital": "1亿美元",
                    "legal_representative": "李勇",
                    "business_scope": "在线K12辅导、AI教育、题库系统"
                },
                "contact_info": {
                    "phone": "010-23456789",
                    "email": "contact@yuanfudao.com",
                    "address": "北京市朝阳区望京SOHO"
                }
            },
            {
                "name": "作业帮教育科技（北京）有限公司",
                "website": "https://www.zuoyebang.com",
                "industry": "K12在线教育",
                "size": "1000+",
                "financing": "E轮",
                "status": "New Lead",
                "current_stage": "L1",
                "location": "北京市西城区",
                "business_info": {
                    "founded_year": "2015",
                    "registered_capital": "8000万美元",
                    "legal_representative": "侯建彬",
                    "business_scope": "拍照搜题、在线辅导、AI教学"
                },
                "contact_info": {
                    "phone": "010-34567890",
                    "email": "contact@zuoyebang.com",
                    "address": "北京市西城区西直门外大街"
                }
            },
            {
                "name": "高途课堂教育科技有限公司",
                "website": "https://www.gaotu100.com",
                "industry": "K12在线教育",
                "size": "200-500",
                "financing": "已上市",
                "status": "New Lead",
                "current_stage": "L1",
                "location": "北京市东城区",
                "business_info": {
                    "founded_year": "2014",
                    "registered_capital": "3000万美元",
                    "legal_representative": "陈向东",
                    "business_scope": "在线直播课、K12学科辅导、素质教育"
                },
                "contact_info": {
                    "phone": "010-45678901",
                    "email": "contact@gaotu100.com",
                    "address": "北京市东城区东直门外大街"
                }
            },
            {
                "name": "掌门教育科技（上海）有限公司",
                "website": "https://www.zhangmen.com",
                "industry": "K12在线教育",
                "size": "500-1000",
                "financing": "已上市",
                "status": "New Lead",
                "current_stage": "L1",
                "location": "上海市浦东新区",
                "business_info": {
                    "founded_year": "2014",
                    "registered_capital": "5000万美元",
                    "legal_representative": "张翼",
                    "business_scope": "1对1在线辅导、K12全科教育、AI智能学习"
                },
                "contact_info": {
                    "phone": "021-12345678",
                    "email": "contact@zhangmen.com",
                    "address": "上海市浦东新区张江高科技园区"
                }
            }
        ]
        
        # 根据关键词过滤（简单匹配）
        if keyword:
            keyword_lower = keyword.lower()
            filtered_leads = [
                lead for lead in mock_leads
                if keyword_lower in lead["name"].lower() 
                or keyword_lower in lead["industry"].lower()
                or keyword_lower in lead.get("location", "").lower()
            ]
            # 如果没有匹配，返回所有模拟数据
            return filtered_leads if filtered_leads else mock_leads
        
        return mock_leads
