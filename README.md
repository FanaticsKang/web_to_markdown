# 网页内容转换工具

一个将网页内容转换为适合大语言模型处理的Markdown格式的工具。

## 功能特性

- ✅ 支持静态和动态网页内容抓取
- ✅ HTML解析与内容清洗
- ✅ Markdown格式转换
- ✅ 异步并发处理
- ✅ 反爬机制和请求优化
- ✅ 命令行界面和API服务

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
python web_to_markdown.py --url https://example.com --output output.md
```

## 使用示例

### 1. 转换单个网页

```bash
# 转换单个URL并自动保存到output目录
python web_to_markdown.py --url https://example.com

# 指定输出文件路径
python web_to_markdown.py --url https://example.com --output my_document.md
```

### 2. 批量转换多个网页

```bash
# 创建URL列表文件
echo "https://example.com/page1
https://example.com/page2
https://example.com/page3" > urls.txt

# 批量转换
python web_to_markdown.py --file urls.txt --batch

# 指定输出目录
python web_to_markdown.py --file urls.txt --batch --output-dir ./converted_docs
```

### 3. 使用配置文件

复制示例配置文件：
```bash
cp .env.example .env
```

编辑 `.env` 文件配置参数：
```ini
# 请求配置
REQUEST_DELAY=1.0
TIMEOUT=30
MAX_RETRIES=3

# 用户代理配置
ROTATE_USER_AGENT=true

# 输出配置
OUTPUT_DIR=./converted_docs
LOG_LEVEL=INFO
```

## 代码集成示例

### 基本使用

```python
import sys
sys.path.insert(0, '.')

from src.web_crawler import crawler
from src.html_parser import html_parser
from src.markdown_converter import markdown_converter

# 抓取网页内容
url = "https://example.com"
html_content = crawler.fetch_html(url)

if html_content:
    # 解析和清洗HTML
    parse_result = html_parser.process_html(html_content, url)
    
    if parse_result['success']:
        # 转换为Markdown
        markdown_content = markdown_converter.convert_to_markdown(parse_result['content'])
        
        # 为LLM优化
        optimized_content = markdown_converter.optimize_for_llm(markdown_content)
        
        # 保存结果
        with open('output.md', 'w', encoding='utf-8') as f:
            f.write(optimized_content)
        
        print("转换成功！")
```

### 批量处理

```python
import os
from pathlib import Path

urls = [
    "https://example.com/page1",
    "https://example.com/page2", 
    "https://example.com/page3"
]

output_dir = Path("./converted_docs")
output_dir.mkdir(exist_ok=True)

for i, url in enumerate(urls, 1):
    print(f"处理第 {i}/{len(urls)} 个URL: {url}")
    
    html_content极速pdf.com = crawler.fetch_html(url)
    if html_content:
        parse_result = html_parser.process_html(html_content, url)
        if parse_result['success']:
            markdown_content = markdown_converter.convert_to_markdown(parse_result['content'])
            optimized_content = markdown_converter.optimize_for_极速pdf.comllm(markdown_content)
            
            # 生成文件名
            filename = f"document_{i}.md"
            output_path = output_dir / filename
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(optimized_content)
            
            print(f"✅ 已保存: {output_path}")
```

## 功能特性

### ✅ 已实现功能
- **网页抓取**: 支持静态HTML内容获取
- **内容清洗**: 自动移除广告、导航栏等噪音内容
- **格式转换**: HTML到Markdown的高质量转换
- **元数据提取**: 自动提取页面标题、描述等信息
- **批量处理**: 支持多个URL的批量转换
- **文件输出**: 自动保存为UTF-8编码的Markdown文件

### 🔄 待实现功能
- 动态网页渲染（JavaScript内容）
- 异步并发处理
- 高级反爬机制
- RESTful API接口

## 常见问题

### Q: 如何处理编码问题？
A: 工具自动检测并处理网页编码，确保中文内容正确显示。

### Q: 支持哪些网站？
A: 目前支持大多数静态HTML网站。动态网站需要后续的Selenium/Playwright支持。

### Q: 输出文件在哪里？
A: 默认保存在 `./output` 目录，可通过 `--output` 或 `--output-dir` 参数指定。

### Q: 极速pdf.com如何查看日志？
A: 日志保存在 `web_to_markdown.log` 文件中，可通过修改 `.env` 文件调整日志级别。

## 性能建议

1. **批量处理**: 使用 `--file` 参数批量处理URL，避免频繁创建连接
2. **请求延迟**: 在 `.env` 中设置合适的 `REQUEST_DELAY` 避免被封IP
3. **错误重试**: 默认3次重试，可在配置中调整 `MAX_RETRIES`

## 输出格式

转换后的Markdown文件包含：
- 原始页面结构（标题、列表、代码块等）
- 优化后的内容布局
- 适合LLM处理的格式
- UTF-8编码确保多语言支持

## 项目结构

```
web_to_markdown/
├── src/                    # 核心源代码
│   ├── web_crawler.py     # 网页抓取模块
│   ├── html_parser.py     # HTML解析模块
│   ├── markdown_converter.py # Markdown转换模块
│   └── web_to_markdown.py # 主程序入口
├── test/                  # 测试文件
│   ├── test_crawler.py    # 抓取模块测试
│   ├── test_parser.py     # 解析模块测试
│   └── test_converter.py  # 转换模块测试
├── requirements.txt       # 依赖包列表
├── .env.example          # 环境配置示例
└── README.md            # 项目说明文档
```

## 配置说明

编辑 `.env` 文件配置代理、请求延迟等参数。