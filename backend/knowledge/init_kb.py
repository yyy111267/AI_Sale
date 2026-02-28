"""知识库初始化脚本"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from knowledge.vector_store import VectorStore, load_documents_from_directory
from knowledge.rag_retriever import RAGRetriever


def init_knowledge_base():
    """初始化知识库"""
    print("=" * 50)
    print("开始初始化知识库...")
    print("=" * 50)
    
    # 1. 创建向量存储
    print("\n[步骤 1/4] 创建向量存储...")
    vector_store = VectorStore(collection_name="crm_knowledge")
    
    # 2. 清空旧数据（可选）
    print("\n[步骤 2/4] 清空旧数据...")
    vector_store.clear()
    
    # 3. 加载文档
    print("\n[步骤 3/4] 加载文档...")
    data_dir = Path(__file__).parent / "data"
    documents = load_documents_from_directory(str(data_dir))
    print(f"共加载 {len(documents)} 个文档片段")
    
    # 4. 添加到向量库
    print("\n[步骤 4/4] 建立向量索引...")
    if documents:
        vector_store.add_documents(documents)
        print("✅ 向量索引建立完成")
    else:
        print("⚠️  没有文档可索引")
    
    # 5. 统计信息
    print("\n" + "=" * 50)
    print("知识库统计信息:")
    stats = vector_store.get_stats()
    print(f"  - 状态: {stats['status']}")
    print(f"  - 文档数量: {stats['document_count']}")
    print(f"  - 集合名称: {stats['collection_name']}")
    print("=" * 50)
    
    # 6. 测试检索
    print("\n测试知识库检索...")
    retriever = RAGRetriever(vector_store)
    
    test_queries = [
        "如何处理客户的价格异议？",
        "产品的核心功能有哪些？",
        "如何开场白？"
    ]
    
    for query in test_queries:
        print(f"\n查询: {query}")
        results = retriever.retrieve(query, top_k=2)
        if results:
            print(f"找到 {len(results)} 个相关结果:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['content'][:100]}...")
                print(f"     [来源: {result['metadata'].get('source', 'unknown')}]")
        else:
            print("  未找到相关结果")
    
    print("\n✅ 知识库初始化完成！")


if __name__ == "__main__":
    init_knowledge_base()
