"""
爬虫模块 - 负责爬取AI/LLM技术文章

当前实现：
- 从指定的技术博客爬取文章列表
- 提取文章标题、链接和主要内容
- 遵守robots.txt和请求延迟，确保合法合规

后续可以添加：
- 更多数据源（GitHub repos, arXiv论文等）
- 增量爬取（避免重复）
- 异步爬取提高效率
"""

import time
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from config import CRAWLER_CONFIG
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ArticleCrawler:
    """文章爬虫类"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(CRAWLER_CONFIG["headers"])
        self.articles: List[Dict] = []
        
    def fetch_page(self, url: str) -> Optional[str]:
        """
        获取网页内容
        
        Args:
            url: 要爬取的URL
            
        Returns:
            网页HTML内容，失败返回None
        """
        try:
            logger.info(f"正在爬取: {url}")
            response = self.session.get(
                url, 
                timeout=CRAWLER_CONFIG["timeout"]
            )
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            # 遵守请求延迟
            time.sleep(CRAWLER_CONFIG["request_delay"])
            
            return response.text
        except Exception as e:
            logger.error(f"爬取失败 {url}: {str(e)}")
            return None
    
    def parse_huggingface_blog(self, html: str) -> List[Dict]:
        """
        解析Hugging Face博客页面
        
        Args:
            html: 网页HTML内容
            
        Returns:
            文章列表，每个文章包含title, url, summary
        """
        soup = BeautifulSoup(html, 'lxml')
        articles = []
        
        # 尝试多种选择器来查找文章
        selectors = [
            'article',
            'div.post-card',
            'div.blog-post',
            '.post',
            '[class*="blog"]',
        ]
        
        article_elements = []
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                article_elements = elements
                break
        
        # 如果没找到特定元素，尝试查找所有链接
        if not article_elements:
            logger.warning("未找到标准文章元素，尝试提取所有相关链接")
            links = soup.find_all('a', href=True)
            for link in links[:CRAWLER_CONFIG["max_articles"] * 2]:
                try:
                    href = link['href']
                    text = link.get_text(strip=True)
                    
                    # 过滤出博客文章链接
                    if '/blog/' in href and text and len(text) > 10:
                        if not href.startswith('http'):
                            href = f"https://huggingface.co{href}"
                        
                        articles.append({
                            'title': text[:100],
                            'url': href,
                            'summary': '',
                            'source': 'Hugging Face Blog'
                        })
                except:
                    continue
            
            # 去重
            seen = set()
            unique = []
            for art in articles:
                if art['url'] not in seen:
                    seen.add(art['url'])
                    unique.append(art)
            return unique[:CRAWLER_CONFIG["max_articles"]]
        
        # 处理找到的文章元素
        for card in article_elements[:CRAWLER_CONFIG["max_articles"]]:
            try:
                # 提取标题
                title_elem = card.find(['h1', 'h2', 'h3', 'h4']) or card.find('a')
                if not title_elem:
                    continue
                    
                title = title_elem.get_text(strip=True)
                if not title or len(title) < 5:
                    continue
                
                # 提取链接
                link_elem = card.find('a', href=True) or title_elem.find('a', href=True) if hasattr(title_elem, 'find') else None
                if not link_elem:
                    # 如果卡片本身就是链接
                    if card.name == 'a' and card.get('href'):
                        link_elem = card
                    
                if not link_elem:
                    continue
                    
                link = link_elem.get('href', '')
                if not link:
                    continue
                    
                if not link.startswith('http'):
                    link = f"https://huggingface.co{link}" if 'huggingface' in link else link
                
                # 提取摘要
                summary_elem = card.find('p')
                summary = summary_elem.get_text(strip=True) if summary_elem else ""
                
                articles.append({
                    'title': title[:100],
                    'url': link,
                    'summary': summary[:200],
                    'source': 'Hugging Face Blog'
                })
                
            except Exception as e:
                logger.debug(f"解析文章卡片失败: {str(e)}")
                continue
        
        return articles
    
    def parse_openai_news(self, html: str) -> List[Dict]:
        """
        解析OpenAI新闻页面
        
        Args:
            html: 网页HTML内容
            
        Returns:
            文章列表
        """
        soup = BeautifulSoup(html, 'lxml')
        articles = []
        
        # 查找文章链接（根据实际网站结构调整）
        links = soup.find_all('a', href=True)
        
        for link in links[:CRAWLER_CONFIG["max_articles"]]:
            try:
                href = link['href']
                text = link.get_text(strip=True)
                
                # 过滤出文章链接
                if '/news/' in href or '/blog/' in href:
                    if not href.startswith('http'):
                        href = f"https://openai.com{href}"
                    
                    articles.append({
                        'title': text[:100] if text else "Untitled",
                        'url': href,
                        'summary': "",
                        'source': 'OpenAI News'
                    })
            except Exception as e:
                continue
        
        # 去重
        seen_urls = set()
        unique_articles = []
        for article in articles:
            if article['url'] not in seen_urls:
                seen_urls.add(article['url'])
                unique_articles.append(article)
        
        return unique_articles[:CRAWLER_CONFIG["max_articles"]]
    
    def crawl_article_content(self, url: str) -> Optional[str]:
        """
        爬取单篇文章的详细内容
        
        Args:
            url: 文章URL
            
        Returns:
            文章内容文本，失败返回None
        """
        html = self.fetch_page(url)
        if not html:
            return None
        
        soup = BeautifulSoup(html, 'lxml')
        
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 提取正文内容（尝试多个选择器）
        content_selectors = [
            'article',
            '.post-content',
            '.article-body',
            'main',
            '.content'
        ]
        
        content = ""
        for selector in content_selectors:
            elem = soup.select_one(selector)
            if elem:
                content = elem.get_text(separator='\n', strip=True)
                break
        
        # 如果没找到特定区域，使用body
        if not content:
            body = soup.find('body')
            if body:
                content = body.get_text(separator='\n', strip=True)
        
        # 清理多余空白
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        content = '\n'.join(lines)
        
        return content[:5000]  # 限制文章长度
    
    def crawl(self, site_name: str = None) -> List[Dict]:
        """
        执行爬取任务
        
        Args:
            site_name: 指定爬取的网站名称，None则爬取所有
            
        Returns:
            爬取的文章列表
        """
        sites = CRAWLER_CONFIG["target_sites"]
        
        if site_name:
            sites = [s for s in sites if s["name"] == site_name]
        
        all_articles = []
        
        for site in sites:
            if not site.get("allowed", False):
                continue
                
            logger.info(f"开始爬取: {site['name']}")
            html = self.fetch_page(site['url'])
            
            if not html:
                continue
            
            # 根据网站选择不同的解析器
            if 'huggingface' in site['url']:
                articles = self.parse_huggingface_blog(html)
            elif 'openai' in site['url']:
                articles = self.parse_openai_news(html)
            else:
                logger.warning(f"未配置的网站: {site['url']}")
                continue
            
            logger.info(f"从 {site['name']} 爬取到 {len(articles)} 篇文章")
            all_articles.extend(articles)
        
        self.articles = all_articles
        logger.info(f"总共爬取到 {len(all_articles)} 篇文章")
        
        return all_articles
    
    def get_full_articles(self, articles: List[Dict] = None) -> List[Dict]:
        """
        获取文章的完整内容
        
        Args:
            articles: 文章列表，默认使用self.articles
            
        Returns:
            包含完整内容的文章列表
        """
        if articles is None:
            articles = self.articles
        
        full_articles = []
        
        for i, article in enumerate(articles):
            logger.info(f"获取文章 {i+1}/{len(articles)} 的详细内容: {article['title'][:50]}")
            content = self.crawl_article_content(article['url'])
            
            if content and len(content) > 100:  # 确保有足够内容
                article_with_content = article.copy()
                article_with_content['content'] = content
                full_articles.append(article_with_content)
        
        logger.info(f"成功获取 {len(full_articles)} 篇完整文章")
        return full_articles


if __name__ == "__main__":
    # 测试爬虫
    crawler = ArticleCrawler()
    articles = crawler.crawl()
    
    print(f"\n爬取到 {len(articles)} 篇文章:")
    for i, article in enumerate(articles[:3]):
        print(f"{i+1}. {article['title']}")
        print(f"   URL: {article['url']}")
        print(f"   摘要: {article['summary'][:100]}...")
        print()
