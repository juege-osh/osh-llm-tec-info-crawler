# 快速开始指南

## 测试状态

✅ **基础功能测试通过**
- 向量数据库（ChromaDB）正常工作
- 文本处理和分块功能正常
- 系统核心架构稳定

## 运行步骤

### 1. 基础测试（推荐先运行）

```bash
python basic_test.py
```

这个测试会验证：
- 向量数据库初始化
- 文档添加和查询
- 文本清洗和分块

**预期输出：** 所有测试通过

### 2. 完整测试（需要下载模型）

```bash
python quick_test.py
```

这个测试会：
- 运行基础测试
- 下载并测试embedding模型（首次约80MB）
- 测试爬虫功能（需要网络）

**注意：** 首次运行需要几分钟下载模型

### 3. 启动主程序

```bash
python main.py
```

程序会询问：
1. 是否爬取新文章？(y/n)
   - 选择 `y`：开始爬取并建立索引
   - 选择 `n`：使用现有数据（如果有的话）

2. 进入交互搜索模式
   - 输入问题，如："什么是Transformer？"
   - 输入 `quit` 或 `exit` 退出

## 常见问题

### Q: 出现编码错误？
A: 已自动修复。程序会在Windows上设置UTF-8编码。

### Q: ChromaDB初始化失败？
A: 已修复API兼容性问题。使用新版ChromaDB的Client()直接初始化。

### Q: 模型下载很慢？
A: 首次运行需要从HuggingFace下载模型（约80MB）。后续会使用缓存。
可以手动预下载：
```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
```

### Q: 爬虫获取不到文章？
A: 可能原因：
1. 网站结构变化 - 已增加容错处理
2. 网络问题 - 检查网络连接
3. 反爬虫限制 - 已设置请求延迟

即使爬虫失败，其他功能仍可正常使用。

### Q: 内存占用高？
A: 内存数据库会占用一定内存。可以：
- 减少 config.py 中的 max_articles
- 重启程序释放内存
- 考虑使用持久化模式（需修改配置）

## 项目结构

```
ai_llm_crawler/
├── config.py           # 配置文件
├── crawler.py          # 爬虫模块
├── embedding.py        # Embedding处理
├── vector_store.py     # 向量知识库
├── main.py            # 主程序
├── basic_test.py      # 基础测试（无需网络）
├── quick_test.py      # 快速测试（需要网络）
├── test.py            # 完整测试
└── requirements.txt   # 依赖列表
```

## 配置说明

编辑 `config.py` 可以调整：

```python
# 爬虫配置
CRAWLER_CONFIG = {
    "max_articles": 10,      # 最大爬取数
    "request_delay": 2,      # 请求延迟（秒）
}

# Embedding配置
EMBEDDING_CONFIG = {
    "model_name": "all-MiniLM-L6-v2",  # 可更换
    "chunk_size": 500,                  # 分块大小
}
```

## 下一步

系统已经可以正常运行！你可以：

1. **立即使用**：运行 `python main.py` 开始探索
2. **添加数据源**：在 `config.py` 中添加更多网站
3. **扩展功能**：参考 README.md 中的功能规划

## 技术栈

- **爬虫**: requests + BeautifulSoup4
- **Embedding**: sentence-transformers (本地模型)
- **向量数据库**: ChromaDB (in-memory)
- **文本处理**: 自定义分块算法

完全本地运行，无需外部API！

---

祝使用愉快！🎉
