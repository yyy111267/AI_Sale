"""RAG 检索器 - 结合检索和生成的知识库查询"""
from typing import List, Dict, Any, Optional
from langchain.docstore.document import Document
from knowledge.vector_store import VectorStore


class RAGRetriever:
    """RAG 检索器，用于从知识库中检索相关内容"""
    
    def __init__(self, vector_store: VectorStore):
        """
        初始化 RAG Retriever
        
        Args:
            vector_store: 向量存储实例
        """
        self.vector_store = vector_store
    
    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        score_threshold: Optional[float] = None,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        检索相关知识
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            score_threshold: 分数阈值，低于此分数的结果将被过滤
            filter: 元数据过滤条件
            
        Returns:
            检索结果列表，每个结果包含 content 和 metadata
        """
        # 执行相似度搜索
        results = self.vector_store.similarity_search_with_score(
            query=query,
            k=top_k,
            filter=filter
        )
        
        # 格式化结果
        formatted_results = []
        for doc, score in results:
            # 如果设置了分数阈值，过滤低分结果
            if score_threshold is not None and score > score_threshold:
                continue
            
            formatted_results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": score
            })
        
        return formatted_results
    
    def retrieve_for_prompt(
        self,
        query: str,
        top_k: int = 3,
        filter: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        检索并格式化为 Prompt 可用的文本
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            filter: 元数据过滤条件
            
        Returns:
            格式化的知识文本
        """
        results = self.retrieve(query=query, top_k=top_k, filter=filter)
        
        if not results:
            return "未找到相关知识。"
        
        # 格式化为文本
        knowledge_text = "【相关知识】\n\n"
        for i, result in enumerate(results, 1):
            knowledge_text += f"{i}. {result['content']}\n\n"
        
        return knowledge_text.strip()
    
    def retrieve_sales_script(
        self,
        scenario: str,
        objection: Optional[str] = None,
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        检索销售话术
        
        Args:
            scenario: 场景描述（如 "开场白", "价格异议"）
            objection: 客户异议（可选）
            top_k: 返回结果数量
            
        Returns:
            话术列表
        """
        # 构建查询
        query = scenario
        if objection:
            query += f" {objection}"
        
        # 只检索销售话术文档
        results = self.retrieve(
            query=query,
            top_k=top_k,
            filter={"source": "sales_scripts.txt"}
        )
        
        return results
    
    def retrieve_product_info(
        self,
        query: str,
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        检索产品信息
        
        Args:
            query: 查询文本（如 "价格", "功能", "ROI"）
            top_k: 返回结果数量
            
        Returns:
            产品信息列表
        """
        results = self.retrieve(
            query=query,
            top_k=top_k,
            filter={"source": "product_manual.txt"}
        )
        
        return results
    
    def format_knowledge_for_llm(
        self,
        results: List[Dict[str, Any]],
        include_metadata: bool = False
    ) -> str:
        """
        格式化知识为 LLM 可读格式
        
        Args:
            results: 检索结果
            include_metadata: 是否包含元数据
            
        Returns:
            格式化的文本
        """
        if not results:
            return "没有找到相关知识。"
        
        formatted = []
        for i, result in enumerate(results, 1):
            text = f"参考资料 {i}:\n{result['content']}"
            
            if include_metadata and result.get('metadata'):
                metadata_str = ", ".join([
                    f"{k}: {v}"
                    for k, v in result['metadata'].items()
                ])
                text += f"\n[来源: {metadata_str}]"
            
            formatted.append(text)
        
        return "\n\n".join(formatted)
