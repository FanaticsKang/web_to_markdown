from bs4 import BeautifulSoup, Comment
import re
from typing import Optional, List, Dict, Any
import logging

class HTMLParser:
    """HTML解析器，负责内容清洗和结构提取"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # 常见噪音内容选择器
        self.noise_selectors = [
            'script', 'style', 'nav', 'footer', 'header', 'aside',
            '.advertisement', '.ad', '.ads', '.ad-container',
            '.social-share', '.share-buttons', '.comment-section',
            '.popup', '.modal', '.cookie-consent',
            '[role="banner"]', '[role="navigation"]', '[role="complementary"]'
        ]
        
        # 需要保留但可能包含噪音的标签
        self.preserve_tags = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 
                           'ul', 'ol', 'li', 'table', 'tr', 'td', 'th',
                           'blockquote', 'pre', 'code', 'a', 'img', 'strong', 'em']
    
    def parse_html(self, html_content: str, url: str = None) -> Optional[BeautifulSoup]:
        """解析HTML内容"""
        try:
            soup = BeautifulSoup(html_content, 'lxml')
            return soup
        except Exception as e:
            self.logger.error(f"HTML解析失败: {e}")
            return None
    
    def remove_noise(self, soup: BeautifulSoup) -> BeautifulSoup:
        """移除噪音内容"""
        # 移除注释
        for comment in soup.find_all(text=lambda text: isinstance(text, Comment)):
            comment.extract()
        
        # 移除噪音元素
        for selector in self.noise_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # 移除空标签
        for tag in soup.find_all():
            if not tag.get_text(strip=True) and not tag.find_all():
                tag.decompose()
        
        return soup
    
    def extract_main_content(self, soup: BeautifulSoup) -> Optional[BeautifulSoup]:
        """提取主要内容区域"""
        # 尝试常见的内容区域选择器
        content_selectors = [
            'article', 'main', '.content', '.main-content',
            '.post-content', '.article-content', '#content'
        ]
        
        for selector in content_selectors:
            content = soup.select_one(selector)
            if content and len(content.get_text(strip=True)) > 100:
                return content
        
        # 如果没有找到明确的内容区域，返回整个body
        return soup.find('body') or soup
    
    def clean_content(self, content: BeautifulSoup) -> str:
        """清理内容，保留结构"""
        # 克隆内容以避免修改原始对象
        cleaned = content.__copy__()
        
        # 移除所有属性，只保留文本和基本结构
        for tag in cleaned.find_all(True):
            # 保留一些重要属性
            keep_attrs = []
            if tag.name == 'a':
                keep_attrs = ['href']
            elif tag.name == 'img':
                keep_attrs = ['src', 'alt']
            
            # 移除其他属性
            attrs = dict(tag.attrs)
            for attr in list(attrs.keys()):
                if attr not in keep_attrs:
                    del tag[attr]
        
        return str(cleaned)
    
    def get_metadata(self, soup: BeautifulSoup, url: str = None) -> Dict[str, Any]:
        """提取页面元数据"""
        metadata = {
            'title': '',
            'description': '',
            'keywords': [],
            'language': 'zh-CN',
            'url': url
        }
        
        # 提取标题
        title_tag = soup.find('title')
        if title_tag:
            metadata['title'] = title_tag.get_text(strip=True)
        
        # 如果没有title标签，尝试h1
        if not metadata['title']:
            h1 = soup.find('h1')
            if h1:
                metadata['title'] = h1.get_text(strip=True)
        
        # 提取meta描述
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            metadata['description'] = meta_desc['content']
        
        # 提取meta关键词
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords and meta_keywords.get('content'):
            metadata['keywords'] = [k.strip() for k in meta_keywords['content'].split(',')]
        
        # 检测语言
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            metadata['language'] = html_tag['lang']
        
        return metadata
    
    def process_html(self, html_content: str, url: str = None) -> Dict[str, Any]:
        """完整处理HTML内容"""
        result = {
            'success': False,
            'content': '',
            'metadata': {},
            'error': None
        }
        
        try:
            # 解析HTML
            soup = self.parse_html(html_content)
            if not soup:
                result['error'] = 'HTML解析失败'
                return result
            
            # 提取元数据
            result['metadata'] = self.get_metadata(soup, url)
            
            # 移除噪音
            cleaned_soup = self.remove_noise(soup)
            
            # 提取主要内容
            main_content = self.extract_main_content(cleaned_soup)
            if not main_content:
                result['error'] = '无法提取主要内容'
                return result
            
            # 清理内容
            cleaned_content = self.clean_content(main_content)
            
            result['content'] = cleaned_content
            result['success'] = True
            
        except Exception as e:
            result['error'] = str(e)
            self.logger.error(f"HTML处理失败: {e}")
        
        return result

# 单例实例
html_parser = HTMLParser()

if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    test_html = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <title>测试页面</title>
        <meta name="description" content="这是一个测试页面">
        <meta name="keywords" content="测试,示例,HTML">
    </head>
    <body>
        <header>导航栏</header>
        <article>
            <h1>主要标题</h1>
            <p>这是一个段落内容。</p>
            <ul>
                <li>列表项1</li>
                <li>列表项2</li>
            </ul>
        </article>
        <aside>侧边栏广告</aside>
        <footer>页脚</footer>
    </body>
    </html>
    """
    
    result = html_parser.process_html(test_html, "https://example.com")
    print(f"处理结果: {result['success']}")
    if result['success']:
        print(f"标题: {result['metadata']['title']}")
        print(f"内容长度: {len(result['content'])}")
        print("内容预览:")
        print(result['content'][:200] + "...")