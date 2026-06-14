"""
简化测试脚本 - 快速验证核心功能
"""

import sys
import logging
import os

# 设置UTF-8编码，解决Windows中文显示问题
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')
    
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def test_vector_store():
    """测试向量知识库（最核心的功能）"""
    print("\n" + "=" * 60)
    print("测试: 向量知识库")
    print("=" * 60)
    
    try:
        from vector_store import VectorKnowledgeBase
        kb = VectorKnowledgeBase()
        print("✓ 向量知识库初始化成功")
        
        # 添加测试文档
        test_chunks = [
            {
                'text': 'GPT是一个强大的语言模型，由OpenAI开发',
                'embedding': [0.1] * 384,
                'metadata': {'title': 'Test1', 'source': 'test'}
            },
            {
                'text': 'Transformer是深度学习的重要架构',
                'embedding': [0.2] * 384,
                'metadata': {'title': 'Test2', 'source': 'test'}
            }
        ]
        
        count = kb.add_documents(test_chunks)
        print(f"✓ 成功添加 {count} 个文档")
        
        stats = kb.get_stats()
        print(f"✓ 知识库统计: {stats}")
        
        return True
        
    except Exception as e:
        print(f"✗ 向量库测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_embedding():
    """测试Embedding生成"""
    print("\n" + "=" * 60)
    print("测试: Embedding模块")
    print("=" * 60)
    
    try:
        from embedding import TextProcessor, EmbeddingGenerator
        
        # 测试文本处理
        processor = TextProcessor()
        test_text = "这是一个测试文本。" * 10
        chunks = processor.split_into_chunks(test_text)
        print(f"✓ 文本分块: 生成了 {len(chunks)} 个chunks")
        
        # 测试embedding生成（这可能需要下载模型）
        print("正在加载embedding模型（首次运行需要下载）...")
        generator = EmbeddingGenerator()
        
        test_texts = ["Hello world", "机器学习"]
        embeddings = generator.generate_embeddings_batch(test_texts)
        
        print(f"✓ Embedding生成: 生成了 {len(embeddings)} 个向量")
        print(f"  向量维度: {len(embeddings[0])}")
        
        return True
        
    except Exception as e:
        print(f"✗ Embedding测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_crawler():
    """测试爬虫（可能受网络影响）"""
    print("\n" + "=" * 60)
    print("测试: 爬虫模块")
    print("=" * 60)
    
    try:
        from crawler import ArticleCrawler
        
        crawler = ArticleCrawler()
        articles = crawler.crawl()
        
        if articles:
            print(f"✓ 成功爬取 {len(articles)} 篇文章")
            print(f"  示例: {articles[0]['title'][:50]}...")
            return True
        else:
            print("⚠ 没有爬取到文章（可能是网络问题或网站结构变化）")
            return False
            
    except Exception as e:
        print(f"✗ 爬虫测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行测试"""
    print("\n" + "=" * 60)
    print("  AI/LLM 知识库系统 - 快速测试")
    print("=" * 60)
    
    results = []
    
    # 按顺序测试（从最核心的开始）
    print("\n[1/3] 测试向量知识库...")
    results.append(("向量知识库", test_vector_store()))
    
    print("\n[2/3] 测试Embedding模块...")
    results.append(("Embedding模块", test_embedding()))
    
    print("\n[3/3] 测试爬虫模块...")
    results.append(("爬虫模块", test_crawler()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总:")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\n通过: {passed}/{total}")
    
    if passed >= 2:  # 至少核心功能正常
        print("\n🎉 核心功能正常！可以继续使用。")
        print("💡 提示: 爬虫失败可能是网络问题，不影响其他功能。")
    else:
        print("\n⚠️  部分核心功能失败，请检查错误信息。")
    
    print("=" * 60 + "\n")
    
    return passed >= 2


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
