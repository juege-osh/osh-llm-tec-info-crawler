"""
向量知识库模块 - 基于ChromaDB的内存向量存储

当前实现：
- 使用ChromaDB的in-memory模式，无需持久化
- 支持添加带embeddings的文档
- 提供语义搜索功能（相似度检索）

后续可以添加：
- 持久化存储选项
- 更复杂的过滤查询
- 向量数据库管理工具
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
from config import VECTOR_DB_CONFIG
import logging
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorKnowledgeBase:
    """向量知识库"""
    
    def __init__(self):
        """
        初始化向量知识库
        
        使用in-memory模式，数据存储在内存中，程序关闭后丢失
        这样设计的好处：
        1. 无需安装和配置数据库
        2. 启动速度快
        3. 适合测试和小规模应用
        """
        logger.info("初始化内存向量知识库...")
        
        # 创建ChromaDB客户端（in-memory模式）
        # 新版本ChromaDB直接使用Client()即为内存模式
        try:
            self.client = chromadb.Client()
            logger.info("ChromaDB客户端创建成功")
        except Exception as e:
            logger.error(f"ChromaDB客户端创建失败: {str(e)}")
            raise
        
        # 创建或获取collection
        collection_name = VECTOR_DB_CONFIG["collection_name"]
        
        try:
            # 尝试获取已存在的collection
            self.collection = self.client.get_collection(name=collection_name)
            logger.info(f"使用已存在的collection: {collection_name}")
        except Exception:
            # 如果不存在则创建新的
            try:
                self.collection = self.client.create_collection(
                    name=collection_name,
                    metadata={"description": "AI/LLM技术文章知识库"}
                )
                logger.info(f"创建新的collection: {collection_name}")
            except Exception as e:
                logger.error(f"创建collection失败: {str(e)}")
                raise
        
        logger.info("向量知识库初始化完成")
    
    def add_documents(self, chunks: List[Dict]) -> int:
        """
        添加文档到知识库
        
        Args:
            chunks: 包含text, embedding, metadata的文档列表
            
        Returns:
            成功添加的文档数量
        """
        if not chunks:
            logger.warning("没有文档需要添加")
            return 0
        
        logger.info(f"开始添加 {len(chunks)} 个文档到知识库...")
        
        # 准备数据
        ids = []
        documents = []
        embeddings = []
        metadatas = []
        
        for chunk in chunks:
            # 生成唯一ID
            doc_id = str(uuid.uuid4())
            ids.append(doc_id)
            
            # 提取文本
            documents.append(chunk['text'])
            
            # 提取embedding
            embeddings.append(chunk['embedding'])
            
            # 提取metadata
            metadatas.append(chunk['metadata'])
        
        # 批量添加到collection
        try:
            self.collection.add(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )
            
            logger.info(f"成功添加 {len(chunks)} 个文档")
            return len(chunks)
            
        except Exception as e:
            logger.error(f"添加文档失败: {str(e)}")
            raise
    
    def search(self, query: str, top_k: int = 5, filter_metadata: Dict = None) -> List[Dict]:
        """
        语义搜索
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            filter_metadata: 元数据过滤条件（可选）
            
        Returns:
            搜索结果列表，每个结果包含document, metadata, distance
        """
        logger.info(f"执行搜索: '{query[:50]}...'")
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=filter_metadata  # 元数据过滤
            )
            
            # 整理结果格式
            formatted_results = []
            
            if results['ids'] and results['ids'][0]:
                for i in range(len(results['ids'][0])):
                    formatted_results.append({
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if 'distances' in results else None
                    })
            
            logger.info(f"找到 {len(formatted_results)} 个相关结果")
            return formatted_results
            
        except Exception as e:
            logger.error(f"搜索失败: {str(e)}")
            raise
    
    def get_stats(self) -> Dict:
        """
        获取知识库统计信息
        
        Returns:
            统计信息字典
        """
        count = self.collection.count()
        
        return {
            'total_documents': count,
            'collection_name': VECTOR_DB_CONFIG["collection_name"]
        }
    
    def delete_all(self):
        """删除所有文档（用于重置）"""
        logger.warning("删除知识库中的所有文档...")
        
        try:
            # 获取所有ID并删除
            all_ids = self.collection.get()['ids']
            if all_ids:
                self.collection.delete(ids=all_ids)
                logger.info(f"已删除 {len(all_ids)} 个文档")
        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            raise
    
    def delete_by_metadata(self, filter_metadata: Dict) -> int:
        """
        根据元数据删除文档
        
        Args:
            filter_metadata: 过滤条件
            
        Returns:
            删除的文档数量
        """
        logger.info(f"根据条件删除文档: {filter_metadata}")
        
        try:
            # 先查询符合条件的文档
            results = self.collection.get(where=filter_metadata)
            ids_to_delete = results['ids']
            
            if ids_to_delete:
                self.collection.delete(ids=ids_to_delete)
                logger.info(f"删除了 {len(ids_to_delete)} 个文档")
                return len(ids_to_delete)
            else:
                logger.info("没有找到符合条件的文档")
                return 0
                
        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            raise


if __name__ == "__main__":
    # 测试向量知识库
    kb = VectorKnowledgeBase()
    
    # 添加测试文档
    test_chunks = [
        {
            'text': 'GPT是一个大型语言模型，由OpenAI开发',
            'embedding': [0.1] * 384,  # 模拟embedding
            'metadata': {'title': 'GPT介绍', 'source': 'test'}
        },
        {
            'text': 'Transformer架构是现代NLP模型的基础',
            'embedding': [0.2] * 384,
            'metadata': {'title': 'Transformer', 'source': 'test'}
        }
    ]
    
    count = kb.add_documents(test_chunks)
    print(f"添加了 {count} 个文档")
    
    # 查看统计
    stats = kb.get_stats()
    print(f"知识库统计: {stats}")
    
    # 注意：由于使用的是模拟embedding，实际搜索需要使用真实的embedding
