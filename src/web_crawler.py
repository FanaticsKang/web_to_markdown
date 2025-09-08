import requests
import time
import random
from typing import Optional, Dict, Any
from fake_useragent import UserAgent
from urllib.parse import urlparse
import logging

class WebCrawler:
    """网页抓取器，支持静态内容获取和基础反爬机制"""
    
    def __init__(self, delay: float = 1.0, max_retries: int = 3, timeout: int = 30):
        self.delay = delay
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = requests.Session()
        self.ua = UserAgent()
        self.last_request_time = 0
        self.logger = logging.getLogger(__name__)
        
        # 设置默认请求头
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
    
    def _get_random_user_agent(self) -> str:
        """获取随机User-Agent"""
        return self.ua.random
    
    def _respect_delay(self):
        """遵守请求延迟"""
        current_time = time.time()
        if current_time - self.last_request_time < self.delay:
            time.sleep(self.delay - (current_time - self.last_request_time))
        self.last_request_time = time.time()
    
    def fetch_html(self, url: str, **kwargs) -> Optional[str]:
        """
        获取网页HTML内容
        
        Args:
            url: 目标URL
            **kwargs: 额外的requests参数
            
        Returns:
            HTML内容字符串或None（如果失败）
        """
        headers = kwargs.pop('headers', {})
        headers['User-Agent'] = self._get_random_user_agent()
        
        for attempt in range(self.max_retries):
            try:
                self._respect_delay()
                
                self.logger.info(f"正在请求: {url} (尝试 {attempt + 1}/{self.max_retries})")
                response = self.session.get(
                    url,
                    headers=headers,
                    timeout=self.timeout,
                    **kwargs
                )
                
                response.raise_for_status()
                
                # 检查内容类型
                content_type = response.headers.get('content-type', '')
                if 'text/html' not in content_type:
                    self.logger.warning(f"非HTML内容类型: {content_type}")
                    return None
                
                # 处理编码
                response.encoding = response.apparent_encoding
                
                self.logger.info(f"成功获取页面: {url}")
                return response.text
                
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"请求失败 (尝试 {attempt + 1}): {e}")
                if attempt == self.max_retries - 1:
                    self.logger.error(f"所有尝试均失败: {url}")
                    return None
                
                # 指数退避重试
                sleep_time = (2 ** attempt) + random.uniform(0, 1)
                time.sleep(sleep_time)
        
        return None
    
    def get_domain(self, url: str) -> str:
        """获取URL的域名"""
        parsed = urlparse(url)
        return parsed.netloc
    
    def close(self):
        """关闭会话"""
        self.session.close()

# 单例实例
crawler = WebCrawler()

if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    test_url = "https://httpbin.org/html"
    
    html = crawler.fetch_html(test_url)
    if html:
        print(f"获取成功，内容长度: {len(html)}")
    else:
        print("获取失败")
    
    crawler.close()