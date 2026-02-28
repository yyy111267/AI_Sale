"""Mock外部数据获取工具"""
from typing import List, Dict, Any
try:
    from langchain.tools import tool
except ImportError:
    def tool(func):
        func._is_tool = True
        return func
import json
import random


# Mock数据池（基于crm_leads.json扩展）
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
        "name": "北京清洁能源技术无限公司",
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
    }
]


@tool
def search_companies(query: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """根据查询和筛选条件搜索企业（Mock实现）
    
    Args:
        query: 搜索关键词或自然语言查询
        filters: 筛选条件，如{"industry": "新能源", "location": "上海", "size": "50-200"}
    
    Returns:
        匹配的企业列表
    """
    if filters is None:
        filters = {}
    
    results = []
    
    # 简单的关键词匹配逻辑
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
    
    # 如果没有匹配结果，返回部分数据（模拟搜索结果）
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


@tool
def enrich_company_info(company_name: str) -> Dict[str, Any]:
    """补全企业详细信息（Mock实现）
    
    Args:
        company_name: 企业名称
    
    Returns:
        企业详细信息，包括工商信息和风险信息
    """
    # 查找匹配的企业
    company = None
    for c in MOCK_COMPANIES:
        if company_name in c["name"] or c["name"] in company_name:
            company = c
            break
    
    if not company:
        # 如果找不到，返回模拟数据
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


@tool
def get_company_risk_info(company_name: str) -> Dict[str, Any]:
    """获取企业风险信息（Mock实现）
    
    Args:
        company_name: 企业名称
    
    Returns:
        风险信息字典
    """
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


@tool
def get_company_business_info(company_name: str) -> Dict[str, Any]:
    """获取企业工商信息（Mock实现）
    
    Args:
        company_name: 企业名称
    
    Returns:
        工商信息字典
    """
    company = None
    for c in MOCK_COMPANIES:
        if company_name in c["name"] or c["name"] in company_name:
            company = c
            break
    
    if not company:
        return {
            "registered_capital": "未知",
            "establishment_date": "未知",
            "legal_representative": "未知",
            "business_scope": "未知"
        }
    
    return company["business_info"]
