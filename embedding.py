"""
Embedding模块 - 负责文本处理和向量嵌入

当前实现：
- 文本分块（将长文章分成小块）
- 使用sentence-transformers生成本地embedding
- 轻量级模型，无需GPU也能运行

后续可以添加：
- 更多分块策略（按段落、按句子等）
- 文本清洗和预处理
- 支持多种embedding模型
"""

import re
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_CONFIG
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextProcessor:
    """文本处理器"""
    
    def __init__(self):
        self.chunk_size = EMBEDDING_CONFIG["chunk_size"]
        self.chunk_overlap = EMBEDDING_CONFIG["chunk_overlap"]
        
    def clean_text(self, text: str) -> str:
        """
        清理文本
        
        Args:
            text: 原始文本
            
        Returns:
            清理后的文本
        """
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符但保留中文、英文和基本标点
        text = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:()\-]', '', text)
        
        return text.strip()
    
    def split_into_chunks(self, text: str) -> List[str]:
        """
        将文本分割成块
        
        Args:
            text: 要分割的文本
            
        Returns:
            文本块列表
        """
        cleaned_text = self.clean_text(text)
        
        if len(cleaned_text) <= self.chunk_size:
            return [cleaned_text]
        
        chunks = []
        start = 0
        
        while start < len(cleaned_text):
            end = start + self.chunk_size
            
            # 尝试在句子边界处切分
            if end < len(cleaned_text):
                # 查找最近的句子结束符
                for sep in ['。', '.', '！', '!', '？', '?', '\n']:
                    last_sep = cleaned_text.rfind(sep, start, end)
                    if last_sep > start:
                        end = last_sep + 1
                        break
            
            chunk = cleaned_text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # 移动起始位置，考虑重叠
            start = end - self.chunk_overlap if end < len(cleaned_text) else len(cleaned_text)
        
        return chunks
    
    def process_article(self, article: Dict) -> List[Dict]:
        """
        处理单篇文章，分割成多个chunk
        
        Args:
            article: 包含title, content的文章字典
            
        Returns:
            chunk列表，每个chunk包含text, metadata
        """
        content = article.get('content', '')
        title = article.get('title', '')
        url = article.get('url', '')
        source = article.get('source', '')
        
        if not content:
            logger.warning(f"文章内容为空: {title}")
            return []
        
        chunks = self.split_into_chunks(content)
        
        processed_chunks = []
        for i, chunk in enumerate(chunks):
            processed_chunks.append({
                'text': chunk,
                'metadata': {
                    'title': title,
                    'url': url,
                    'source': source,
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                }
            })
        
        logger.info(f"文章 '{title[:50]}...' 被分割成 {len(chunks)} 个chunks")
        return processed_chunks
    
    def process_articles(self, articles: List[Dict]) -> List[Dict]:
        """
        批量处理文章
        
        Args:
            articles: 文章列表
            
        Returns:
            所有文章的chunks列表
        """
        all_chunks = []
        
        for article in articles:
            chunks = self.process_article(article)
            all_chunks.extend(chunks)
        
        logger.info(f"总共处理出 {len(all_chunks)} 个chunks")
        return all_chunks


class EmbeddingGenerator:
    """Embedding生成器"""
    
    def __init__(self):
        model_name = EMBEDDING_CONFIG["model_name"]
        logger.info(f"加载embedding模型: {model_name}")
        
        try:
            # 设置日志级别，减少HuggingFace的冗余输出
            import warnings
            warnings.filterwarnings('ignore')
            
            self.model = SentenceTransformer(model_name)
            logger.info("模型加载成功")
        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            logger.error("提示: 首次运行需要下载模型，请确保网络连接正常")
            raise
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        为单个文本生成embedding
        
        Args:
            text: 输入文本
            
        Returns:
            embedding向量
        """
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"生成embedding失败: {str(e)}")
            raise
    
    def generate_embeddings_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        批量生成embeddings
        
        Args:
            texts: 文本列表
            batch_size: 批处理大小
            
        Returns:
            embeddings列表
        """
        try:
            embeddings = self.model.encode(
                texts, 
                batch_size=batch_size,
                convert_to_numpy=True,
                show_progress_bar=True
            )
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"批量生成embedding失败: {str(e)}")
            raise
    
    def embed_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """
        为所有chunks生成embeddings
        
        Args:
            chunks: 文本块列表
            
        Returns:
            包含embedding的chunks列表
        """
        texts = [chunk['text'] for chunk in chunks]
        
        logger.info(f"开始为 {len(texts)} 个chunks生成embeddings...")
        embeddings = self.generate_embeddings_batch(texts)
        
        # 将embeddings添加到chunks中
        embedded_chunks = []
        for chunk, embedding in zip(chunks, embeddings):
            embedded_chunk = chunk.copy()
            embedded_chunk['embedding'] = embedding
            embedded_chunks.append(embedded_chunk)
        
        logger.info("Embeddings生成完成")
        return embedded_chunks


if __name__ == "__main__":
    # 测试文本处理
    processor = TextProcessor()
    
    test_text = """
    大型语言模型（LLM）是人工智能领域的重要突破。
    它们能够理解和生成自然语言文本。GPT、BERT等模型在多个NLP任务中表现出色。
    Transformer架构是现代LLM的基础。它通过自注意力机制捕捉长距离依赖关系。
    """ * 10
    
    chunks = processor.split_into_chunks(test_text)
    print(f"文本被分割成 {len(chunks)} 个chunks")
    for i, chunk in enumerate(chunks[:3]):
        print(f"\nChunk {i+1} ({len(chunk)} 字符):")
        print(chunk[:100] + "...")
    
    # 测试embedding生成
    print("\n\n测试Embedding生成...")
    generator = EmbeddingGenerator()
    
    test_texts = ["Hello world", "机器学习是人工智能的分支"]
    embeddings = generator.generate_embeddings_batch(test_texts)
    
    print(f"\n生成了 {len(embeddings)} 个embeddings")
    print(f"第一个embedding维度: {len(embeddings[0])}")
    print(f"前5个值: {embeddings[0][:5]}")
