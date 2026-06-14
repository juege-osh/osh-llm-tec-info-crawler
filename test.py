"""
快速测试脚本 - 验证系统各组件是否正常工作
"""

from crawler import ArticleCrawler
from embedding import TextProcessor, EmbeddingGenerator
from vector_store import VectorKnowledgeBase
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_crawler():
    """测试爬虫模块"""
    print("\n" + "=" * 60)
    print("测试1: 爬虫模块")
    print("=" * 60)
    
    try:
        crawler = ArticleCrawler()
        articles = crawler.crawl()
        
        if articles:
            print(f"✓ 成功爬取 {len(articles)} 篇文章")
            print(f"示例文章: {articles[0]['title'][:50]}...")
            return True
        else:
            print("✗ 没有爬取到文章（可能是网络问题或网站结构变化）")
            return False
            
    except Exception as e:
        print(f"✗ 爬虫测试失败: {str(e)}")
        return False


def test_embedding():
    """测试Embedding模块"""
    print("\n" + "=" * 60)
    print("测试2: Embedding模块")
    print("=" * 60)
    
    try:
        # 测试文本处理
        processor = TextProcessor()
        test_text = "这是一个测试文本。" * 20
        chunks = processor.split_into_chunks(test_text)
        print(f"✓ 文本分块: 生成了 {len(chunks)} 个chunks")
        
        # 测试embedding生成
        generator = EmbeddingGenerator()
        test_texts = ["Hello world", "机器学习"]
        embeddings = generator.generate_embeddings_batch(test_texts)
        
        print(f"✓ Embedding生成: 生成了 {len(embeddings)} 个向量")
        print(f"  向量维度: {len(embeddings[0])}")
        
        return True
        
    except Exception as e:
        print(f"✗ Embedding测试失败: {str(e)}")
        return False


def test_vector_store():
    """测试向量知识库"""
    print("\n" + "=" * 60)
    print("测试3: 向量知识库")
    print("=" * 60)
    
    try:
        kb = VectorKnowledgeBase()
        
        # 添加测试文档
        test_chunks = [
            {
                'text': 'GPT是一个强大的语言模型',
                'embedding': [0.1] * 384,
                'metadata': {'title': 'Test1', 'source': 'test'}
            },
            {
                'text': 'Transformer是深度学习架构',
                'embedding': [0.2] * 384,
                'metadata': {'title': 'Test2', 'source': 'test'}
            }
        ]
        
        count = kb.add_documents(test_chunks)
        print(f"✓ 添加文档: 成功添加 {count} 个文档")
        
        # 查看统计
        stats = kb.get_stats()
        print(f"✓ 知识库统计: {stats}")
        
        return True
        
    except Exception as e:
        print(f"✗ 向量库测试失败: {str(e)}")
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("  AI/LLM 知识库系统 - 组件测试")
    print("=" * 60)
    
    results = []
    
    # 运行测试
    results.append(("爬虫模块", test_crawler()))
    results.append(("Embedding模块", test_embedding()))
    results.append(("向量知识库", test_vector_store()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总:")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(r for _, r in results)
    
    if all_passed:
        print("\n🎉 所有测试通过！系统可以正常使用。")
    else:
        print("\n⚠️  部分测试失败，请检查相关模块。")
    
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
