"""
主程序 - 整合爬虫、Embedding和向量知识库

当前功能：
- 爬取AI/LLM技术文章
- 处理和生成embeddings
- 存储到向量知识库
- 提供交互式搜索

后续可以添加：
- Web界面（Flask/FastAPI）
- 定时自动更新
- 更多数据源
- 搜索结果可视化
"""

import sys
import os

# 设置UTF-8编码，解决Windows中文显示问题
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')

from crawler import ArticleCrawler
from embedding import TextProcessor, EmbeddingGenerator
from vector_store import VectorKnowledgeBase
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AILLMKnowledgeSystem:
    """AI/LLM知识库系统主类"""
    
    def __init__(self):
        logger.info("=" * 60)
        logger.info("初始化 AI/LLM 知识库系统")
        logger.info("=" * 60)
        
        # 初始化各个组件
        self.crawler = ArticleCrawler()
        self.text_processor = TextProcessor()
        self.embedding_generator = EmbeddingGenerator()
        self.knowledge_base = VectorKnowledgeBase()
        
        logger.info("所有组件初始化完成\n")
    
    def crawl_and_index(self, site_name: str = None, max_articles: int = None):
        """
        爬取文章并建立索引
        
        Args:
            site_name: 指定爬取的网站，None则爬取所有
            max_articles: 最大文章数
        """
        logger.info("\n" + "=" * 60)
        logger.info("步骤1: 爬取文章")
        logger.info("=" * 60)
        
        # 爬取文章列表
        articles = self.crawler.crawl(site_name)
        
        if not articles:
            logger.warning("没有爬取到任何文章")
            return False
        
        logger.info(f"\n获取文章详细内容...")
        full_articles = self.crawler.get_full_articles(articles[:max_articles])
        
        if not full_articles:
            logger.warning("没有获取到完整的文章内容")
            return False
        
        logger.info(f"\n成功获取 {len(full_articles)} 篇完整文章\n")
        
        # 处理文本
        logger.info("=" * 60)
        logger.info("步骤2: 文本处理和分块")
        logger.info("=" * 60)
        
        chunks = self.text_processor.process_articles(full_articles)
        
        if not chunks:
            logger.warning("没有生成任何文本块")
            return False
        
        # 生成embeddings
        logger.info("\n" + "=" * 60)
        logger.info("步骤3: 生成Embeddings")
        logger.info("=" * 60)
        
        embedded_chunks = self.embedding_generator.embed_chunks(chunks)
        
        # 存储到知识库
        logger.info("\n" + "=" * 60)
        logger.info("步骤4: 存储到向量知识库")
        logger.info("=" * 60)
        
        count = self.knowledge_base.add_documents(embedded_chunks)
        
        # 显示统计信息
        stats = self.knowledge_base.get_stats()
        logger.info(f"\n知识库统计: {stats}")
        
        logger.info("\n" + "=" * 60)
        logger.info("✓ 索引建立完成！")
        logger.info("=" * 60)
        
        return True
    
    def search(self, query: str, top_k: int = 5):
        """
        搜索知识库
        
        Args:
            query: 搜索查询
            top_k: 返回结果数量
            
        Returns:
            搜索结果列表
        """
        logger.info(f"\n执行搜索: '{query}'")
        
        results = self.knowledge_base.search(query, top_k=top_k)
        
        if not results:
            print("\n未找到相关结果")
            return []
        
        print("\n" + "=" * 60)
        print(f"搜索结果 (Top {len(results)}):")
        print("=" * 60)
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. 相似度得分: {1 - result['distance']:.4f}" if result['distance'] else f"\n{i}.")
            print(f"   来源: {result['metadata'].get('source', 'Unknown')}")
            print(f"   标题: {result['metadata'].get('title', 'Unknown')[:80]}")
            print(f"   内容片段:")
            
            # 显示相关内容片段
            content = result['document']
            if len(content) > 300:
                content = content[:300] + "..."
            
            # 缩进显示
            for line in content.split('\n'):
                print(f"     {line}")
        
        print("\n" + "=" * 60)
        
        return results
    
    def interactive_mode(self):
        """交互式搜索模式"""
        print("\n" + "=" * 60)
        print("进入交互式搜索模式")
        print("输入搜索问题，输入 'quit' 或 'exit' 退出")
        print("=" * 60 + "\n")
        
        while True:
            try:
                query = input("\n请输入搜索问题: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("再见！")
                    break
                
                if not query:
                    continue
                
                self.search(query, top_k=5)
                
            except KeyboardInterrupt:
                print("\n\n再见！")
                break
            except Exception as e:
                logger.error(f"搜索出错: {str(e)}")
                print(f"错误: {str(e)}")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("  AI/LLM 技术知识库系统 v0.1.0")
    print("=" * 60)
    print("\n这是一个轻量级的AI/LLM技术内容爬取和检索系统")
    print("特点：完全本地运行，使用内存数据库，无需外部依赖\n")
    
    try:
        # 创建系统实例
        system = AILLMKnowledgeSystem()
        
        # 询问用户是否要爬取新文章
        choice = input("\n是否要爬取并索引新文章？(y/n): ").strip().lower()
        
        if choice == 'y':
            success = system.crawl_and_index()
            
            if not success:
                print("\n爬取失败，请检查网络连接或稍后重试")
                return
        else:
            print("\n跳过爬取步骤，使用现有知识库")
        
        # 检查知识库是否有数据
        stats = system.knowledge_base.get_stats()
        if stats['total_documents'] == 0:
            print("\n知识库为空，请先爬取文章")
            return
        
        # 进入交互搜索模式
        system.interactive_mode()
        
    except Exception as e:
        logger.error(f"程序运行出错: {str(e)}", exc_info=True)
        print(f"\n错误: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
