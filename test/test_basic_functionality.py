#!/usr/bin/env python3
"""测试网页内容转换工具的基本功能"""

import sys
import os
import tempfile
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_web_crawler():
    """测试网页抓取功能"""
    print("=== 测试网页抓取功能 ===")
    from web_crawler import crawler
    
    # 测试有效的HTML页面
    test_url = "https://httpbin.org/html"
    html_content = crawler.fetch_html(test_url)
    
    if html_content:
        print(f"✅ 网页抓取成功")
        print(f"   内容长度: {len(html_content)} 字符")
        print(f"   包含HTML标签: {'<html>' in html_content and '</html>' in html_content}")
        return html_content
    else:
        print("❌ 网页抓取失败")
        return None

def test_html_parser(html_content):
    """测试HTML解析功能"""
    print("\n=== 测试HTML解析功能 ===")
    from html_parser import html_parser
    
    result = html_parser.process_html(html_content, "https://httpbin.org/html")
    
    if result['success']:
        print("✅ HTML解析成功")
        print(f"   元数据: {result['metadata']}")
        print(f"   清理后内容长度: {len(result['content'])} 字符")
        return result['content']
    else:
        print(f"❌ HTML解析失败: {result['error']}")
        return None

def test_markdown_conversion(cleaned_html):
    """测试Markdown转换功能"""
    print("\n=== 测试Markdown转换功能 ===")
    from markdown_converter import markdown_converter
    
    try:
        markdown_content = markdown_converter.convert_to_markdown(cleaned_html)
        print("✅ Markdown转换成功")
        print(f"   Markdown内容长度: {len(markdown_content)} 字符")
        
        # 显示部分预览
        print("\n📋 Markdown预览 (前200字符):")
        preview = markdown_content[:200].replace('\n', ' ')
        print(f"   {preview}...")
        
        return markdown_content
    except Exception as e:
        print(f"❌ Markdown转换失败: {e}")
        return None

def test_save_to_file(markdown_content):
    """测试文件保存功能"""
    print("\n=== 测试文件保存功能 ===")
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
        f.write(markdown_content)
        temp_file = f.name
    
    # 检查文件是否创建成功
    if os.path.exists(temp_file):
        file_size = os.path.getsize(temp_file)
        print(f"✅ 文件保存成功")
        print(f"   文件路径: {temp_file}")
        print(f"   文件大小: {file_size} 字节")
        
        # 清理临时文件
        os.unlink(temp_file)
        return True
    else:
        print("❌ 文件保存失败")
        return False

def main():
    """主测试函数"""
    print("🚀 开始测试网页内容转换工具的基本功能\n")
    
    # 测试网页抓取
    html_content = test_web_crawler()
    if not html_content:
        return False
    
    # 测试HTML解析
    cleaned_html = test_html_parser(html_content)
    if not cleaned_html:
        return False
    
    # 测试Markdown转换
    markdown_content = test_markdown_conversion(cleaned_html)
    if not markdown_content:
        return False
    
    # 测试文件保存
    save_success = test_save_to_file(markdown_content)
    
    print(f"\n🎯 测试结果: {'所有测试通过' if save_success else '部分测试失败'}")
    return save_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)