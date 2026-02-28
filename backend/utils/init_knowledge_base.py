"""初始化知识库数据"""
from database import SessionLocal, init_db
from models import KnowledgeBase
import json


def init_knowledge_base():
    """初始化知识库数据"""
    db = SessionLocal()
    
    try:
        # 检查是否已有数据
        count = db.query(KnowledgeBase).count()
        if count > 0:
            print("知识库已有数据，跳过初始化")
            return
        
        # 异议处理话术
        objection_handling = [
            {
                "category": "objection_handling",
                "title": "价格异议处理",
                "content": "我理解您对价格的关注。我们的产品虽然价格略高，但考虑到我们的技术优势、服务质量和长期价值，这个投资是非常值得的。我们可以根据您的具体需求，提供更灵活的方案和付款方式。",
                "tags": ["价格", "贵", "预算"]
            },
            {
                "category": "objection_handling",
                "title": "竞品对比话术",
                "content": "感谢您提到竞品。我们的产品在XX方面有独特优势（具体说明），而且我们提供更完善的售后服务和技术支持。我们可以安排一次深度演示，让您更直观地看到差异。",
                "tags": ["竞品", "竞争对手", "对比"]
            },
            {
                "category": "objection_handling",
                "title": "需求不明确处理",
                "content": "没关系，很多客户一开始也不确定具体需求。我们可以先了解一下您目前遇到的挑战和目标，然后为您推荐最适合的解决方案。您方便分享一下当前的情况吗？",
                "tags": ["需求", "不确定", "了解"]
            },
            {
                "category": "objection_handling",
                "title": "时间不紧急处理",
                "content": "我理解，每个企业都有自己的节奏。不过，早一点开始规划，可以避免后续的紧急情况。我们可以先做一个初步的方案，等您准备好时就可以直接推进。",
                "tags": ["时间", "不急", "再考虑"]
            }
        ]
        
        # 产品介绍
        product_intro = [
            {
                "category": "product_intro",
                "title": "核心功能概述",
                "content": "我们的产品主要解决XX问题，核心功能包括：1）功能A - 帮助您实现XX；2）功能B - 提升XX效率；3）功能C - 降低XX成本。这些功能都是基于我们多年的行业经验开发的。",
                "tags": ["功能", "介绍", "概述"]
            },
            {
                "category": "product_intro",
                "title": "技术优势",
                "content": "我们的技术优势主要体现在：1）采用最新的XX技术架构，性能提升XX%；2）AI智能分析，准确率达到XX%；3）安全可靠，通过XX认证。这些优势让我们的产品在市场上具有明显竞争力。",
                "tags": ["技术", "优势", "竞争力"]
            },
            {
                "category": "product_intro",
                "title": "应用场景",
                "content": "我们的产品适用于多种场景：1）场景A - 帮助XX行业解决XX问题；2）场景B - 提升XX效率；3）场景C - 降低XX成本。已经有XX家客户在使用，效果显著。",
                "tags": ["场景", "应用", "案例"]
            }
        ]
        
        # 竞品对比
        competitor_comparison = [
            {
                "category": "competitor_comparison",
                "title": "与竞品A的对比",
                "content": "相比竞品A，我们的优势在于：1）功能更全面，覆盖XX场景；2）性能更优，响应速度提升XX%；3）服务更完善，提供7x24小时支持。而且我们的价格更具竞争力。",
                "tags": ["竞品A", "对比", "优势"]
            },
            {
                "category": "competitor_comparison",
                "title": "与竞品B的对比",
                "content": "竞品B在某些方面确实不错，但我们在XX方面有明显优势。我们的产品采用XX技术，在XX场景下表现更出色。而且我们提供更灵活的定制化服务。",
                "tags": ["竞品B", "对比", "差异化"]
            },
            {
                "category": "competitor_comparison",
                "title": "综合竞争优势",
                "content": "综合来看，我们的产品在功能完整性、技术先进性、服务质量和性价比方面都有明显优势。更重要的是，我们专注于XX领域，对行业理解更深，能提供更专业的解决方案。",
                "tags": ["综合", "优势", "专业"]
            }
        ]
        
        # 插入数据
        all_knowledge = objection_handling + product_intro + competitor_comparison
        
        for kb_data in all_knowledge:
            kb = KnowledgeBase(
                category=kb_data["category"],
                title=kb_data["title"],
                content=kb_data["content"],
                tags=json.dumps(kb_data["tags"], ensure_ascii=False)
            )
            db.add(kb)
        
        db.commit()
        print(f"成功初始化 {len(all_knowledge)} 条知识库数据")
        
    except Exception as e:
        db.rollback()
        print(f"初始化知识库失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    init_knowledge_base()
