#!/usr/bin/env python3
"""
网页内容转换工具 - 将网页转换为适合LLM处理的Markdown格式
"""

import argparse
import logging
import os
import sys
from typing import Optional, List
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from web_crawler import crawler
from html_parser import html_parser
from markdown_converter import markdown_converter

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('web_to_markdown.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

class WebToMarkdown:
    """网页转Markdown主程序"""
    
    def __init__(self):
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def process_url(self, url: str, output_path: Optional[str] = None) -> bool:
        """
        处理单个URL
        
        Args:
            url: 目标URL
            output_path: 输出文件路径
            
        Returns:
            处理是否成功
        """
        logger.info(f"开始处理URL: {url}")
        
        try:
            # 1. 抓取网页内容
            html_content = crawler.fetch_html(url)
            if not html_content:
                logger.error(f"网页抓取失败: {url}")
                return False
            
            # 2. 解析和清洗HTML
            parse_result = html_parser.process_html(html_content, url)
            if not parse_result['success']:
                logger.error(f"HTML解析失败: {parse_result['error']}")
                return False
            
            # 3. 转换为Markdown
            markdown_content = markdown_converter.convert_to_markdown(parse_result['content'])
            
            # 4. 为LLM优化
            optimized_content = markdown_converter.optimize_for_llm(markdown_content)
            
            # 5. 保存结果
            if output_path:
                output_file = Path(output_path)
            else:
                # 自动生成文件名
                domain = crawler.get_domain(url)
                title = parse_result['metadata']['title'] or 'untitled'
                # 清理文件名中的非法字符
                safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
                safe_title = safe_title.replace(' ', '_')[:50]
                output_file = self.output_dir / f"{domain}_{safe_title}.md"
            
            # 确保输出目录存在
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # 写入文件
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(optimized_content)
            
            logger.info(f"转换完成: {url} -> {output_file}")
            print(f"✅ 转换成功: {output_file}")
            
            return True
            
        except Exception as e:
            logger.error(f"处理过程中发生错误: {e}")
            print(f"❌ 处理失败: {e}")
            return False
    
    def process_urls(self, urls: List[str], output_dir: Optional[str] = None) -> dict:
        """
        批量处理多个URL
        
        Args:
            urls: URL列表
            output_dir: 输出目录
            
        Returns:
            处理结果统计
        """
        results = {
            'total': len(urls),
            'success': 0,
            'failed': 0,
            'failed_urls': []
        }
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] 处理: {url}")
            
            output_path = None
            if output_dir:
                domain = crawler.get_domain(url)
                output_path = os.path.join(output_dir, f"{domain}_{i}.md")
            
            success = self.process_url(url, output_path)
            
            if success:
                results['success'] += 1
            else:
                results['failed'] += 1
                results['failed_urls'].append(url)
        
        return results
    
    def close(self):
        """清理资源"""
        crawler.close()

def main():
    """命令行入口点"""
    parser = argparse.ArgumentParser(
        description="网页内容转换工具 - 将网页转换为适合LLM处理的Markdown格式",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python web_to_markdown.py --url https://example.com
  python web_to_markdown.py --url https://example.com --output my_document.md
  python web_to_markdown.py --file urls.txt --batch
        """
    )
    
    parser.add_argument('--url', '-u', help='单个目标URL')
    parser.add_argument('--file', '-f', help='包含多个URL的文件路径')
    parser.add_argument('--output', '-o', help='输出文件路径')
    parser.add_argument('--output-dir', '-d', help='批量处理时的输出目录')
    parser.add_argument('--batch', '-b', action='store_true', help='启用批量模式')
    
    args = parser.parse_args()
    
    if not args.url and not args.file:
        parser.print_help()
        return
    
    converter = WebToMarkdown()
    
    try:
        if args.url:
            # 处理单个URL
            success = converter.process_url(args.url, args.output)
            if not success:
                sys.exit(1)
                
        elif args.file:
            # 批量处理URL文件
            if not os.path.exists(args.file):
                print(f"错误: 文件不存在 {args.file}")
                sys.exit(1)
            
            with open(args.file, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            
            if not urls:
                print("错误: 文件中没有有效的URL")
                sys.exit(1)
            
            print(f"找到 {len(urls)} 个URL，开始批量处理...")
            results = converter.process_urls(urls, args.output_dir)
            
            print(f"\n📊 处理完成:")
            print(f"  总计: {results['total']}")
            print(f"  成功: {results['success']}")
            print(f"  失败: {results['failed']}")
            
            if results['failed_urls']:
                print(f"\n❌ 失败的URL:")
                for url in results['failed_urls']:
                    print(f"  - {url}")
    
    except KeyboardInterrupt:
        print("\n⏹️  用户中断操作")
    except Exception as e:
        print(f"❌ 发生未预期错误: {e}")
        logger.exception("未预期错误")
        sys.exit(1)
    finally:
        converter.close()

if __name__ == "__main__":
    main()