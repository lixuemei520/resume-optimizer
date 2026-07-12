"""
简历导出工具

将优化后的简历导出为整洁的 Markdown 文件。

使用方法：
    python exporter.py  # 导出最近的优化结果
    python exporter.py --format md
    python exporter.py --from-file data/last_optimized_resume.json --output 我的优化简历.md
"""

import argparse
import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_json(path):
    full_path = os.path.join(PROJECT_ROOT, path) if not os.path.isabs(path) else path
    if os.path.exists(full_path):
        with open(full_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def export_to_md(resume_text, output_path):
    """导出为 Markdown 文件（可直接复制使用）"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(resume_text)
    return output_path


def export_with_header(resume_text, output_path, metadata=None):
    """导出为带生成信息的 Markdown"""
    lines = []
    lines.append("---")
    if metadata:
        lines.append(f"generated_at: {metadata.get('generated_at', 'unknown')}")
        lines.append(f"source: {metadata.get('source_file', 'unknown')}")
    lines.append("---")
    lines.append("")
    lines.append(resume_text)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return output_path


def main():
    parser = argparse.ArgumentParser(description='简历导出工具')
    parser.add_argument('--from-file', help='从指定JSON文件读取（默认从最新优化结果）')
    parser.add_argument('--output', '-o', default='我的优化简历.md', help='输出文件名（默认：我的优化简历.md）')
    parser.add_argument('--with-header', action='store_true', help='添加文件头信息')
    args = parser.parse_args()
    
    # 加载数据
    if args.from_file:
        data = load_json(args.from_file)
    else:
        data = load_json('data/last_optimized_resume.json')
    
    if not data:
        print("❌ 找不到优化结果。请先运行简历重构功能。")
        print("   也可以手动指定：python exporter.py --from-file <路径>")
        return
    
    resume_text = data.get('full_resume', '')
    if not resume_text:
        print("❌ 优化结果中没有简历正文")
        return
    
    # 确定输出路径
    output_dir = os.path.join(PROJECT_ROOT, 'data')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, args.output)
    
    # 导出
    if args.with_header:
        export_with_header(resume_text, output_path, metadata=data)
    else:
        export_to_md(resume_text, output_path)
    
    print(f"✅ 已导出: {output_path}")
    print(f"   文件大小: {os.path.getsize(output_path)} 字节")
    print(f"   你可以直接打开该文件使用")


if __name__ == '__main__':
    main()
