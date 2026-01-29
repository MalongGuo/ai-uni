#!/usr/bin/env python3
"""
批量获取 uXui 手册文档的脚本

使用方法:
    python3 scripts/fetch-uxui-docs.py

注意: 需要安装 requests 和 beautifulsoup4
    pip install requests beautifulsoup4
"""

import requests
from bs4 import BeautifulSoup
import os
import time
from pathlib import Path

# 章节链接映射
SECTIONS = {
    "01-快速开始": {
        "03-目录结构": "https://www.lesscode.work/sections/b5b992af665c96b67ba79a2cd28cb8cc.html",
        "04-更新日志": "https://www.lesscode.work/sections/c2161c4347f49242c55b9bd35e4d1b3b.html",
        "05-二次开发": "https://www.lesscode.work/sections/ca56d0d8ae87e8e79f89b88b5bb6a059.html",
    },
    "02-基础样式": {
        "01-框架样式": "https://www.lesscode.work/sections/bee7b39ab5bf528f8d59a8af622700af.html",
        "02-文本样式": "https://www.lesscode.work/sections/3564af76e861133b5cf89092ce3b099d.html",
        "03-常用样式": "https://www.lesscode.work/sections/dfd1930636265d4fb58af4fabb3a47d6.html",
        "04-字体图标": "https://www.lesscode.work/sections/c3a314aba67e2d43b8af67d896efaaa5.html",
        "05-通用标题": "https://www.lesscode.work/sections/53fd334c4a66e5e0fbb18d8ecd179ea2.html",
        "06-徽章角标": "https://www.lesscode.work/sections/21d4b18f160ca5d6e6c988b9b86ff31c.html",
    },
    # ... 更多章节
}

def fetch_section(url, output_path):
    """获取单个章节内容"""
    try:
        print(f"正在获取: {url}")
        response = requests.get(url, timeout=10)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取主要内容
        article = soup.find('article') or soup.find('main') or soup.find('body')
        
        # 提取标题
        title = soup.find('h1')
        title_text = title.get_text().strip() if title else "未命名"
        
        # 提取所有内容
        content = []
        content.append(f"# {title_text}\n")
        content.append(f"**来源**: [{url}]({url})\n")
        content.append("\n---\n\n")
        
        # 提取段落和代码块
        for element in article.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'pre', 'code', 'table']):
            if element.name.startswith('h'):
                level = int(element.name[1])
                text = element.get_text().strip()
                if text:
                    content.append(f"{'#' * level} {text}\n\n")
            elif element.name == 'p':
                text = element.get_text().strip()
                if text:
                    content.append(f"{text}\n\n")
            elif element.name == 'pre' or (element.name == 'code' and element.parent.name == 'pre'):
                code = element.get_text()
                if code.strip():
                    # 判断代码语言
                    lang = element.get('class', [])
                    lang_str = lang[0] if lang else ''
                    if 'vue' in lang_str or 'html' in lang_str:
                        content.append(f"```vue\n{code}\n```\n\n")
                    elif 'scss' in lang_str or 'css' in lang_str:
                        content.append(f"```scss\n{code}\n```\n\n")
                    elif 'uts' in lang_str or 'ts' in lang_str or 'js' in lang_str:
                        content.append(f"```uts\n{code}\n```\n\n")
                    elif 'json' in lang_str:
                        content.append(f"```json\n{code}\n```\n\n")
                    else:
                        content.append(f"```\n{code}\n```\n\n")
            elif element.name == 'table':
                # 处理表格
                rows = element.find_all('tr')
                table_content = []
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    cell_texts = [cell.get_text().strip() for cell in cells]
                    if cell_texts:
                        table_content.append("| " + " | ".join(cell_texts) + " |")
                
                if table_content:
                    # 添加表头分隔符
                    if len(table_content) > 0:
                        header = table_content[0]
                        cols = header.count('|') - 1
                        separator = "|" + "|".join(["---"] * cols) + "|"
                        content.append(header + "\n")
                        content.append(separator + "\n")
                        for row in table_content[1:]:
                            content.append(row + "\n")
                        content.append("\n")
        
        content.append("\n---\n\n")
        content.append("**最后更新**: 2026年\n")
        content.append("**维护者**: MalongGuo\n")
        content.append("**Email**: linuxc2012@163.com\n")
        
        # 保存文件
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(''.join(content))
        
        print(f"✓ 已保存: {output_path}")
        time.sleep(1)  # 避免请求过快
        return True
        
    except Exception as e:
        print(f"✗ 获取失败 {url}: {e}")
        return False

def main():
    """主函数"""
    base_dir = Path(__file__).parent.parent / "docs" / "uxui-manual"
    
    total = 0
    success = 0
    
    for category, sections in SECTIONS.items():
        category_dir = base_dir / category
        for filename, url in sections.items():
            total += 1
            output_path = category_dir / f"{filename}.md"
            
            # 如果文件已存在，跳过
            if output_path.exists():
                print(f"⊘ 已存在，跳过: {output_path}")
                continue
            
            if fetch_section(url, output_path):
                success += 1
    
    print(f"\n完成! 成功: {success}/{total}")

if __name__ == "__main__":
    main()

