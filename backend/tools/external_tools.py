"""外部数据获取工具 - 重构版"""
from typing import Dict, Any, List
from tools.base_tool import BaseTool
import random


# Mock 数据池
MOCK_COMPANIES = [
    {
        "name": "上海未来能源科技有限公司",
        "website": "www.future-energy.com",
        "industry": "新能源",
        "size": "50-200",
        "financing": "Series B",
        "location": "上海",
        "business_info": {
            "registered_capital": "5000万",
            "establishment_date": "2018-05-15",
            "legal_representative": "张总",
            "business_scope": "新能源设备研发、生产、销售"
        },
        "risk_info": {
            "risk_level": "低",
            "lawsuits": 0,
            "executions": 0
        }
    },
    {
        "name": "江苏绿色动力集团",
        "website": "www.green-power.com",
        "industry": "新能源",
        "size": "1000+",
        "financing": "IPO",
        "location": "江苏",
        "business_info": {
            "registered_capital": "2亿",
            "establishment_date": "2010-03-20",
            "legal_representative": "李总",
            "business_scope": "绿色能源开发、投资、运营"
        },
        "risk_info": {
            "risk_level": "低",
            "lawsuits": 1,
            "executions": 0
        }
    },
    {
        "name": "北京清洁能源技术有限公司",
        "website": "www.clean-tech.com",
        "industry": "新能源",
        "size": "200-500",
        "financing": "Series A",
        "location": "北京",
        "business_info": {
            "registered_capital": "3000万",
            "establishment_date": "2015-08-10",
            "legal_representative": "王总",
            "business_scope": "清洁能源技术研发、咨询服务"
        },
        "risk_info": {
            "risk_level": "中",
            "lawsuits": 2,
            "executions": 0
        }
    },
    {
        "name": "深圳智能装备制造有限公司",
        "website": "www.smart-equip.com",
        "industry": "智能制造",
        "size": "200-500",
        "financing": "Series B",
        "location": "深圳",
        "business_info": {
            "registered_capital": "8000万",
            "establishment_date": "2016-11-25",
            "legal_representative": "陈总",
            "business_scope": "智能装备设计、制造、销售"
        },
        "risk_info": {
            "risk_level": "低",
            "lawsuits": 0,
            "executions": 0
        }
    },
    {
        "name": "杭州人工智能科技股份有限公司",
        "website": "www.ai-tech.com",
        "industry": "人工智能",
        "size": "1000+",
        "financing": "Series C",
        "location": "杭州",
        "business_info": {
            "registered_capital": "1.5亿",
            "establishment_date": "2014-02-18",
            "legal_representative": "刘总",
            "business_scope": "AI算法研发、AI产品开发"
        },
        "risk_info": {
            "risk_level": "低",
            "lawsuits": 0,
            "executions": 0
        }
    },
    {
        "name": "学而思国际教育科技（北京）有限公司",
        "website": "https://www.xueersi.com",
        "industry": "K12在线教育",
        "size": "1000+",
        "financing": "已上市",
        "location": "北京市海淀区",
        "business_info": {
            "registered_capital": "5亿",
            "establishment_date": "2003-01-15",
            "legal_representative": "张邦鑫",
            "business_scope": "在线教育平台、K12辅导、师资培训"
        },
        "risk_info": {
            "risk_level": "低",
            "lawsuits": 0,
            "executions": 0
        }
    },
    {
        "name": "北京新东方教育科技集团",
        "website": "https://www.xdf.cn",
        "industry": "K12教育培训",
        "size": "1000+",
        "financing": "已上市",
        "location": "北京市海淀区",
        "business_info": {
            "registered_capital": "10亿",
            "establishment_date": "1993-11-16",
            "legal_representative": "俞敏洪",
            "business_scope": "语言培训、K12辅导、留学咨询"
        },
        "risk_info": {
            "risk_level": "低",
            "lawsuits": 0,
            "executions": 0
        }
    }
]


class SearchCompaniesTool(BaseTool):
    """企业搜索工具"""
    
    def get_name(self) -> str:
        return "search_companies"
    
    def get_description(self) -> str:
        return "根据查询条件搜索企业线索。支持关键词搜索和精确筛选（行业、地区、规模等）。"
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "搜索关键词或自然语言查询"
                },
                "filters": {
                    "type": "object",
                    "description": "筛选条件，如 {industry: '新能源', location: '上海'}",
                    "default": {}
                }
            },
            "required": ["query"]
        }
    
    def get_examples(self) -> List[Dict[str, Any]]:
        return [
            {
                "input": {"query": "新能源", "filters": {"location": "上海"}},
                "output": "返回上海的新能源企业列表"
            },
            {
                "input": {"query": "K12教育"},
                "output": "返回K12教育行业的企业列表"
            }
        ]
    
    def _execute(self, query: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """执行企业搜索"""
        if filters is None:
            filters = {}
        
        results = []
        query_lower = query.lower()
        
        for company in MOCK_COMPANIES:
            match = True
            
            # 检查筛选条件
            if "industry" in filters and company.get("industry") != filters["industry"]:
                match = False
            if "location" in filters and company.get("location") != filters["location"]:
                match = False
            if "size" in filters and company.get("size") != filters["size"]:
                match = False
            
            # 检查查询关键词
            if match:
                if any(keyword in company["name"].lower() or 
                       keyword in company.get("industry", "").lower() or
                       keyword in company.get("location", "").lower()
                       for keyword in query_lower.split()):
                    results.append({
                        "name": company["name"],
                        "website": company["website"],
                        "industry": company["industry"],
                        "size": company["size"],
                        "financing": company["financing"],
                        "location": company.get("location", "")
                    })
        
        # 如果没有匹配结果，返回部分数据
        if not results:
            results = random.sample(MOCK_COMPANIES, min(3, len(MOCK_COMPANIES)))
            results = [{
                "name": c["name"],
                "website": c["website"],
                "industry": c["industry"],
                "size": c["size"],
                "financing": c["financing"],
                "location": c.get("location", "")
            } for c in results]
        
        return results


class EnrichCompanyInfoTool(BaseTool):
    """企业信息补全工具"""
    
    def get_name(self) -> str:
        return "enrich_company_info"
    
    def get_description(self) -> str:
        return "补全企业详细信息，包括工商信息、融资情况、风险信息等。"
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "company_name": {
                    "type": "string",
                    "description": "企业名称"
                }
            },
            "required": ["company_name"]
        }
    
    def _execute(self, company_name: str) -> Dict[str, Any]:
        """执行信息补全"""
        # 查找匹配的企业
        company = None
        for c in MOCK_COMPANIES:
            if company_name in c["name"] or c["name"] in company_name:
                company = c
                break
        
        if not company:
            return {
                "name": company_name,
                "business_info": {
                    "registered_capital": "未知",
                    "establishment_date": "未知",
                    "legal_representative": "未知",
                    "business_scope": "未知"
                },
                "risk_info": {
                    "risk_level": "未知",
                    "lawsuits": 0,
                    "executions": 0
                }
            }
        
        return {
            "name": company["name"],
            "website": company["website"],
            "industry": company["industry"],
            "size": company["size"],
            "financing": company["financing"],
            "location": company.get("location", ""),
            "business_info": company["business_info"],
            "risk_info": company["risk_info"]
        }


class GetCompanyRiskInfoTool(BaseTool):
    """企业风险信息查询工具"""
    
    def get_name(self) -> str:
        return "get_company_risk_info"
    
    def get_description(self) -> str:
        return "获取企业风险信息，包括风险等级、诉讼记录、被执行记录、信用评分等。"
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "company_name": {
                    "type": "string",
                    "description": "企业名称"
                }
            },
            "required": ["company_name"]
        }
    
    def _execute(self, company_name: str) -> Dict[str, Any]:
        """获取风险信息"""
        company = None
        for c in MOCK_COMPANIES:
            if company_name in c["name"] or c["name"] in company_name:
                company = c
                break
        
        if not company:
            return {
                "risk_level": "未知",
                "lawsuits": 0,
                "executions": 0,
                "credit_score": 70
            }
        
        return {
            **company["risk_info"],
            "credit_score": random.randint(60, 95)
        }
