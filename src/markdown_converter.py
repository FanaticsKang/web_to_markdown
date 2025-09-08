import markdownify
from typing import Optional, Dict, Any
import re
import logging

class MarkdownConverter:
    """Markdown格式转换器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # 配置markdownify选项
        self.md_converter = markdownify.MarkdownConverter(
            heading_style=markdownify.ATX,
            bullets='-',  # 使用短横线作为列表符号
            strong_em_symbol='*',  # 使用星号加粗和斜体
            autolinks=True,
            default_title=False,
            escape_underscores=False,
            escape_asterisks=False
        )
    
    def convert_to_markdown(self, html_content: str, **kwargs) -> str:
        """
        将HTML转换为Markdown
        
        Args:
            html_content: HTML内容字符串
            **kwargs: 额外的转换选项
            
        Returns:
            Markdown格式的字符串
        """
        try:
            # 预处理HTML，确保良好的转换效果
            processed_html = self._preprocess_html(html_content)
            
            # 转换为Markdown
            markdown_text = self.md_converter.convert(processed_html)
            
            # 后处理Markdown，优化格式
            processed_markdown = self._postprocess_markdown(markdown_text)
            
            return processed_markdown
            
        except Exception as e:
            self.logger.error(f"Markdown转换失败: {e}")
            raise
    
    def _preprocess_html(self, html_content: str) -> str:
        """预处理HTML内容，优化转换效果"""
        # 移除多余的空白字符
        html_content = re.sub(r'\s+', ' ', html_content)
        
        # 确保代码块有正确的格式
        html_content = re.sub(r'<pre><code>(.*?)</code></pre>', 
                            r'<pre>\1</pre>', html_content, flags=re.DOTALL)
        
        return html_content
    
    def _postprocess_markdown(self, markdown_text: str) -> str:
        """后处理Markdown内容，优化可读性"""
        # 清理多余的空行
        markdown_text = re.sub(r'\n{3,}', '\n\n', markdown_text)
        
        # 修复代码块格式
        markdown_text = re.sub(r'```\s*\n', '```\n', markdown_text)
        markdown_text = re.sub(r'\n\s*```', '\n```', markdown_text)
        
        # 确保标题前后有空行
        markdown_text = re.sub(r'(\n)(#+ .+?)(\n)(?=[^#\n])', r'\1\2\n\3', markdown_text)
        
        # 清理行首和行尾的空白
        lines = markdown_text.split('\n')
        cleaned_lines = [line.strip() for line in lines]
        markdown_text = '\n'.join(cleaned_lines)
        
        return markdown_text.strip()
    
    def optimize_for_llm(self, markdown_text: str) -> str:
        """为LLM优化Markdown内容"""
        # 移除过长的空白行
        markdown_text = re.sub(r'\n{4,}', '\n\n', markdown_text)
        
        # 确保代码块格式正确（使用标准Markdown语法）
        markdown_text = re.sub(r'```text(\s*\n)', r'```\1', markdown_text)
        
        # 添加文件头信息（可选）
        header = "# 网页内容转换结果\n\n"
        markdown_text = header + markdown_text
        
        return markdown_text
    
    def batch_convert(self, html_contents: Dict[str, str]) -> Dict[str, str]:
        """
        批量转换HTML内容到Markdown
        
        Args:
            html_contents: 字典格式的HTML内容，key为标识符，value为HTML内容
            
        Returns:
            字典格式的Markdown内容
        """
        results = {}
        
        for key, html_content in html_contents.items():
            try:
                markdown_content = self.convert_to_markdown(html_content)
                results[key] = markdown_content
                self.logger.info(f"成功转换: {key}")
            except Exception as e:
                self.logger.error(f"转换失败 {key}: {e}")
                results[key] = f"转换失败: {str(e)}"
        
        return results

# 单例实例
markdown_converter = MarkdownConverter()

if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    test_html = """
    <!DOCTYPE html>
    <html>
    <body>
        <h1>测试标题</h1>
        <p>这是一个<strong>加粗</strong>的段落。</p>
        <ul>
            <li>列表项1</li>
            <li>列表项2</li>
        </ul>
        <pre><code>print("Hello World")</code></pre>
        <p>访问<a href="https://example.com">示例网站</a>。</p>
    </body>
    </html>
    """
    
    try:
        result = markdown_converter.convert_to_markdown(test_html)
        print("转换结果:")
        print(result)
        
        # 测试LLM优化
        optimized = markdown_converter.optimize_for_llm(result)
        print("\n优化后:")
        print(optimized)
        
    except Exception as e:
        print(f"转换失败: {e}")