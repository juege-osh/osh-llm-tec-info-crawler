# AI/LLM 技术知识库系统

一个轻量级的、完全本地运行的AI/LLM技术内容爬取和语义检索系统。

## ✨ 特点

- 🚀 **完全本地运行**：无需外部API，所有处理在本地完成
- 💾 **内存数据库**：使用ChromaDB in-memory模式，无需安装数据库
- 🔍 **语义搜索**：基于向量嵌入的相似度检索
- 📦 **轻量级**：适合个人使用和小型部署
- 🔒 **合法合规**：遵守robots.txt，设置请求延迟，尊重网站政策

## 📋 功能

### 当前实现（v0.1.0）

1. **爬虫模块**
   - 从Hugging Face Blog和OpenAI News爬取文章
   - 提取标题、链接和内容
   - 遵守请求限制

2. **文本处理**
   - 智能文本分块
   - 文本清洗和预处理
   - 支持中英文混合

3. **Embedding生成**
   - 使用sentence-transformers本地模型
   - 批量处理提高效率
   - 轻量级模型（all-MiniLM-L6-v2）

4. **向量知识库**
   - ChromaDB内存存储
   - 语义相似度搜索
   - 元数据过滤

### 计划添加的功能

#### 短期（下一步可以做的）

- [ ] **更多数据源**
  - arXiv论文摘要
  - GitHub热门AI项目README
  - Medium AI相关文章
  
- [ ] **增量爬取**
  - 记录已爬取的URL
  - 避免重复爬取
  - 只更新新内容

- [ ] **持久化存储选项**
  - 可选的文件系统持久化
  - 导出/导入知识库

- [ ] **Web界面**
  - 简单的Flask/FastAPI前端
  - 可视化搜索结果
  - 文章浏览

#### 中期

- [ ] **异步爬虫**
  - 提高爬取效率
  - 并发处理多个网站

- [ ] **更智能的分块策略**
  - 按段落分块
  - 保持语义完整性
  - 代码块特殊处理

- [ ] **RAG增强**
  - 结合LLM生成答案
  - 引用来源标注
  - 多轮对话支持

- [ ] **定时任务**
  - 自动定期更新知识库
  - 邮件通知新功能

#### 长期

- [ ] **多语言支持**
  - 中文专用embedding模型
  - 跨语言检索

- [ ] **知识图谱**
  - 实体识别和关系抽取
  - 可视化知识网络

- [ ] **个性化推荐**
  - 基于用户兴趣推荐文章
  - 学习用户偏好

## 🚀 快速开始

### 环境要求

- Python 3.8+
- 网络连接（首次需要下载embedding模型）

### 安装步骤

1. **克隆或下载项目**
```bash
cd ai_llm_crawler
```

2. **创建虚拟环境（推荐）**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **运行测试**
```bash
python test.py
```

5. **启动主程序**
```bash
python main.py
```

### 使用流程

1. **首次运行**：选择 `y` 爬取并索引文章
2. **等待处理**：系统会自动爬取、处理和建立索引
3. **开始搜索**：输入你的问题，例如：
   - "什么是Transformer？"
   - "GPT模型的原理"
   - "如何微调LLM？"

## 📁 项目结构

```
ai_llm_crawler/
├── config.py           # 配置文件
├── crawler.py          # 爬虫模块
├── embedding.py        # Embedding处理
├── vector_store.py     # 向量知识库
├── main.py            # 主程序入口
├── test.py            # 测试脚本
├── requirements.txt   # 依赖列表
└── README.md          # 说明文档
```

## ⚙️ 配置说明

编辑 `config.py` 文件可以自定义：

### 爬虫配置
```python
CRAWLER_CONFIG = {
    "max_articles": 10,      # 最大爬取文章数
    "request_delay": 2,      # 请求延迟（秒）
    "timeout": 30            # 超时时间
}
```

### Embedding配置
```python
EMBEDDING_CONFIG = {
    "model_name": "all-MiniLM-L6-v2",  # 可更换其他模型
    "chunk_size": 500,                  # 文本块大小
    "chunk_overlap": 50                 # 重叠大小
}
```

## 🔧 常见问题

### Q: 首次运行很慢？
A: 首次运行需要下载embedding模型（约80MB），后续会使用缓存。

### Q: 爬取不到文章？
A: 可能是网站结构变化或网络问题。检查控制台日志，或稍后重试。

### Q: 内存占用高？
A: 内存数据库会占用一定内存。可以减少 `max_articles` 或重启程序释放内存。

### Q: 如何添加新的数据源？
A: 在 `config.py` 中添加网站配置，在 `crawler.py` 中实现对应的解析方法。

## 📝 开发说明

### 添加新的爬虫源

1. 在 `config.py` 的 `target_sites` 中添加新网站
2. 在 `crawler.py` 中实现解析方法，如 `parse_your_site()`
3. 在 `crawl()` 方法中添加路由逻辑

### 更换Embedding模型

修改 `config.py` 中的 `model_name`，支持的模型见 [sentence-transformers](https://www.sbert.net/docs/pretrained_models.html)

推荐模型：
- `all-MiniLM-L6-v2` - 轻量快速（默认）
- `all-mpnet-base-v2` - 质量更好
- `paraphrase-multilingual-MiniLM-L12-v2` - 多语言支持

## ⚖️ 法律声明

本项目仅用于学习和研究目的：
- 遵守目标网站的 robots.txt 协议
- 设置合理的请求延迟，不对服务器造成压力
- 不爬取付费或受版权保护的内容
- 尊重知识产权，合理使用公开的技术博客和文档

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 📮 联系方式

如有问题或建议，欢迎提Issue。

---

**Enjoy exploring AI/LLM knowledge! 🎉**
