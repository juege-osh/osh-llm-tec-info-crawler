"""
基础功能测试 - 不依赖网络下载
"""

import sys
import os

# 设置UTF-8编码
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')

print("=" * 60)
print("AI/LLM Knowledge Base - Basic Test")
print("=" * 60)

# Test 1: Vector Store
print("\n[1/2] Testing Vector Store...")
try:
    from vector_store import VectorKnowledgeBase
    
    kb = VectorKnowledgeBase()
    print("[OK] Vector store initialized")
    
    # Add test documents
    test_chunks = [
        {
            'text': 'GPT is a powerful language model',
            'embedding': [0.1] * 384,
            'metadata': {'title': 'Test1', 'source': 'test'}
        },
        {
            'text': 'Transformer is important for deep learning',
            'embedding': [0.2] * 384,
            'metadata': {'title': 'Test2', 'source': 'test'}
        }
    ]
    
    count = kb.add_documents(test_chunks)
    print(f"[OK] Added {count} documents")
    
    stats = kb.get_stats()
    print(f"[OK] Stats: {stats}")
    
    print("[PASS] Vector Store Test\n")
    
except Exception as e:
    print(f"[FAIL] Vector Store Test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Text Processing
print("\n[2/2] Testing Text Processor...")
try:
    from embedding import TextProcessor
    
    processor = TextProcessor()
    
    # Test text cleaning
    test_text = "This is a   test   text.  " * 5
    cleaned = processor.clean_text(test_text)
    print(f"[OK] Text cleaning works")
    
    # Test chunking
    long_text = "Sentence one. Sentence two. " * 20
    chunks = processor.split_into_chunks(long_text)
    print(f"[OK] Text chunking: generated {len(chunks)} chunks")
    
    print("[PASS] Text Processor Test\n")
    
except Exception as e:
    print(f"[FAIL] Text Processor Test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("=" * 60)
print("All basic tests passed!")
print("=" * 60)
print("\nNote: Embedding model download is not tested here.")
print("It will be downloaded on first use in main.py")
print("=" * 60)
