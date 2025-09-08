#!/usr/bin/env python3
"""测试各个模块功能的脚本"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from web_crawler import crawler
    print("[OK] Web crawler 模块导入成功")
except ImportError as e:
    print(f"[ERROR] Web crawler 导入失败: {e}")
    sys.exit(1)

try:
    from html_parser import html_parser
    print("[OK] HTML parser 模块导入成功")
except ImportError as e:
    print(f"[ERROR] HTML parser 导入失败: {e}")
    sys.exit(1)

try:
    from markdown_converter import markdown_converter
    print("[OK] Markdown converter 模块导入成功")
except ImportError as e:
    print(f"[ERROR] Markdown converter 导入失败: {e}")
    sys.exit(1)

# 测试网页抓取
print("\n[TEST] 测试网页抓取...")
test_url = "https://httpbin.org/html"
html_content = crawler.fetch_html(test_url)

if html_content:
    print(f"[OK] 网页抓取成功，内容长度: {len(html_content)}")
    
    # 测试HTML解析
    print("\n[TEST] 测试HTML解析...")
    parse_result = html_parser.process_html(html_content, test_url)
    
    if parse_result['success']:
        print(f"[OK] HTML解析成功，元数据: {parse_result['metadata']}")
        
        # 测试Markdown转换
        print("\n[TEST] 测试Markdown转换...")
        try:
            markdown_content = markdown_converter.convert_to_markdown(parse_result['content'])
            print(f"[OK] Markdown转换成功，内容长度: {len(markdown_content)}")
            print("\n[PREVIEW] Markdown预览:")
            print(markdown_content[:200] + "...")
            
        except Exception as e:
            print(f"[ERROR] Markdown转换失败: {e}")
    else:
        print(f"[ERROR] HTML解析失败: {parse_result['error']}")
else:
    print("[ERROR] 网页抓取失败")

crawler.close()
print("\n[DONE] 测试完成")