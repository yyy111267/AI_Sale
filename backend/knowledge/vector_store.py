"""向量存储 - 基于 Chroma 的向量数据库封装"""
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from app_config import settings


class VectorStore:
    """向量存储管理器"""
    
    def __init__(
        self,
        collection_name: str = "crm_knowledge",
        persist_directory: Optional[str] = None
    ):
        """
        初始化向量存储
        
        Args:
            collection_name: 集合名称
            persist_directory: 持久化目录
        """
        self.collection_name = collection_name
        
        # 设置持久化目录
        if persist_directory is None:
            self.persist_directory = str(Path(__file__).parent / "chroma_db")
        else:
            self.persist_directory = persist_directory
        
        # 初始化 Embeddings（使用 OpenAI 兼容接口，DeepSeek 也支持）
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.DEEPSEEK_API_KEY,
            openai_api_base=settings.DEEPSEEK_BASE_URL
        )
        
        # 初始化或加载 Chroma
        self.vectorstore = None
        self._load_or_create()
    
    def _load_or_create(self):
        """加载已有的向量库或创建新的"""
        try:
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
            print(f"✅ 成功加载向量库: {self.collection_name}")
        except Exception as e:
            print(f"⚠️  加载向量库失败，将创建新的: {e}")
            self.vectorstore = None
    
    def add_documents(self, documents: List[Document]):
        """
        添加文档到向量库
        
        Args:
            documents: 文档列表
        """
        if not documents:
            return
        
        if self.vectorstore is None:
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                collection_name=self.collection_name,
                persist_directory=self.persist_directory
            )
        else:
            self.vectorstore.add_documents(documents)
        
        # 持久化
        self.vectorstore.persist()
        print(f"✅ 成功添加 {len(documents)} 个文档片段到向量库")
    
    def add_texts(
        self,
        texts: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None
    ):
        """
        添加文本到向量库
        
        Args:
            texts: 文本列表
            metadatas: 元数据列表
        """
        documents = [
            Document(page_content=text, metadata=meta or {})
            for text, meta in zip(texts, metadatas or [{}] * len(texts))
        ]
        self.add_documents(documents)
    
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        相似度搜索
        
        Args:
            query: 查询文本
            k: 返回结果数量
            filter: 元数据过滤条件
            
        Returns:
            相关文档列表
        """
        if self.vectorstore is None:
            return []
        
        return self.vectorstore.similarity_search(
            query=query,
            k=k,
            filter=filter
        )
    
    def similarity_search_with_score(
        self,
        query: str,
        k: int = 5,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[tuple[Document, float]]:
        """
        相似度搜索（带分数）
        
        Args:
            query: 查询文本
            k: 返回结果数量
            filter: 元数据过滤条件
            
        Returns:
            (文档, 分数) 元组列表
        """
        if self.vectorstore is None:
            return []
        
        return self.vectorstore.similarity_search_with_score(
            query=query,
            k=k,
            filter=filter
        )
    
    def clear(self):
        """清空向量库"""
        if self.vectorstore:
            self.vectorstore.delete_collection()
            self.vectorstore = None
            print(f"✅ 已清空向量库: {self.collection_name}")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取向量库统计信息"""
        if self.vectorstore is None:
            return {"status": "empty", "document_count": 0}
        
        try:
            count = self.vectorstore._collection.count()
            return {
                "status": "active",
                "document_count": count,
                "collection_name": self.collection_name
            }
        except:
            return {"status": "unknown", "document_count": 0}


def load_documents_from_directory(directory: str) -> List[Document]:
    """
    从目录加载文档
    
    Args:
        directory: 文档目录路径
        
    Returns:
        文档列表
    """
    documents = []
    doc_dir = Path(directory)
    
    if not doc_dir.exists():
        print(f"⚠️  目录不存在: {directory}")
        return documents
    
    # 文本分割器
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""]
    )
    
    # 遍历目录中的文本文件
    for file_path in doc_dir.glob("*.txt"):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 分割文本
            chunks = text_splitter.split_text(content)
            
            # 创建文档
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "source": file_path.name,
                        "chunk_id": i,
                        "total_chunks": len(chunks)
                    }
                )
                documents.append(doc)
            
            print(f"✅ 加载文件: {file_path.name} ({len(chunks)} 个片段)")
        
        except Exception as e:
            print(f"❌ 加载文件失败 {file_path.name}: {e}")
    
    return documents
