# 爬虫配置
CRAWLER_CONFIG = {
    # 爬取的网站列表（合法的AI/LLM技术博客和文档）
    "target_sites": [
        {
            "name": "Hugging Face Blog",
            "url": "https://huggingface.co/blog",
            "allowed": True
        },
        {
            "name": "OpenAI Blog",
            "url": "https://openai.com/news",
            "allowed": True
        }
    ],
    
    # 请求头
    "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    },
    
    # 请求延迟（秒），避免对服务器造成压力
    "request_delay": 2,
    
    # 最大爬取文章数
    "max_articles": 10,
    
    # 超时时间（秒）
    "timeout": 30
}

# Embedding配置
EMBEDDING_CONFIG = {
    # 使用的embedding模型（本地模型，无需API）
    "model_name": "all-MiniLM-L6-v2",  # 轻量级模型，速度快
    
    # 文本分块配置
    "chunk_size": 500,  # 每块字符数
    "chunk_overlap": 50  # 重叠字符数
}

# 向量数据库配置
VECTOR_DB_CONFIG = {
    # 使用内存模式（不持久化）
    "persist_directory": None,  # None表示使用in-memory模式
    "collection_name": "ai_llm_knowledge"
}
