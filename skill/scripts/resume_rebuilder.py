"""
简历重构工具（AI增强版）

AI 核心价值：
  传统简历修改只是"替换关键词+调整格式"。
  本工具通过 DeepSeek 大模型，综合诊断结果、匹配分析、STAR 改写结果，
  做出一份完整的、可直接使用的优化版简历。
  包括：重新组织结构、强化弱动词、补充量化数据、调整技能排序、优化项目描述。
  没有 AI，无法做到这种需要综合多份分析结果的结构化重写。

使用方法：
    export DEEPSEEK_API_KEY=sk-xxxxx
    python resume_rebuilder.py --resume <简历文件路径>
    python resume_rebuilder.py --resume <路径> --jd <JD路径>  # 带岗位匹配的优化
"""

import argparse
import os
import re
import json
import requests

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


def load_json(path):
    """加载JSON文件，不存在返回None"""
    full_path = os.path.join(PROJECT_ROOT, path) if not os.path.isabs(path) else path
    if os.path.exists(full_path):
        with open(full_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def call_deepseek(system_prompt, user_prompt):
    api_key = os.environ.get('DEEPSEEK_API_KEY')
    if not api_key:
        raise ValueError("请先设置环境变量 DEEPSEEK_API_KEY")
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.4,
        "max_tokens": 3000
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def ai_rebuild_resume(resume_text, jd_text=None, diagnosis=None, match_result=None):
    """
    使用 DeepSeek 生成完整优化简历
    """
    context_parts = [f"【原简历】\n{resume_text}"]
    
    if jd_text:
        context_parts.append(f"\n【目标岗位JD】\n{jd_text}")
    
    if diagnosis:
        dims = diagnosis.get('diagnosis', {}).get('dimensions', {})
        issues = diagnosis.get('diagnosis', {}).get('top_issues', [])
        context_parts.append(f"\n【简历诊断结果】\n各维度评分：{json.dumps(dims, ensure_ascii=False, indent=2)}")
        if issues:
            context_parts.append(f"\n最需解决的问题：{json.dumps(issues, ensure_ascii=False)}")
    
    if match_result:
        match = match_result.get('match_result', {})
        gap = match.get('gap_analysis', '')
        missing = match.get('missing_tech', [])
        suggestions = match.get('top_suggestions', [])
        context_parts.append(f"\n【岗位匹配分析】\n差距分析：{gap}\n缺失技能：{missing}\n改进建议：{suggestions}")
    
    system_prompt = """你是一位资深简历优化专家。

根据用户提供的原简历以及已有的诊断/匹配分析结果，生成一版完整的优化简历。

优化要求：
1. 保持SCAMPER原则中的S（Substitute）：将弱动词替换为强动词
2. 保持一页原则：内容精炼，不超一页
3. 每个项目/经历必须有STAR结构
4. 量化数据优先：用数字说话
5. 技能排序优化：最重要的放前面
6. 项目描述要有技术栈标注
7. 去掉"负责、参与、协助"等弱动词

输出格式要求：
- 输出完整的简历文本（不是部分修改）
- 包含标准区块：个人信息、教育背景、技能、项目经历
- 每段经历以STAR格式呈现
- 末尾附上"修改说明"，列出主要改了什么
"""
    
    user_prompt = "\n\n".join(context_parts) + "\n\n请生成完整优化版简历。"
    
    result = call_deepseek(system_prompt, user_prompt)
    
    # 提取简历正文和修改说明
    rebuild = {"full_resume": result}
    
    # 尝试分离修改说明
    if "修改说明" in result:
        parts = result.split("修改说明", 1)
        rebuild["full_resume"] = parts[0].strip()
        rebuild["change_log"] = "修改说明" + parts[1].strip()
    
    return rebuild


def print_rebuild_result(result):
    """输出重构结果"""
    print("=" * 60)
    print("  📄 优化版简历")
    print("=" * 60)
    print()
    print(result.get('full_resume', ''))
    print()
    
    change_log = result.get('change_log', '')
    if change_log:
        print("─" * 60)
        print("  📝 修改说明")
        print("─" * 60)
        print(change_log)
        print()
    
    print("=" * 60)
    print("  📌 以上优化由 DeepSeek AI 生成")
    print("     改不改、怎么改，最终决定由你来做")
    print("=" * 60)


def save_rebuild(result, resume_path):
    """保存优化结果"""
    output_dir = os.path.join(PROJECT_ROOT, 'data')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'last_optimized_resume.json')
    
    save_data = {
        **result,
        "source_file": resume_path,
        "generated_at": __import__('datetime').datetime.now().isoformat()
    }
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)
    print(f"  💾 优化结果已保存: {output_path}")
    
    # 同时保存纯文本版，方便直接使用
    txt_path = os.path.join(output_dir, 'optimized_resume.md')
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(result.get('full_resume', ''))
    print(f"  💾 纯文本版已保存: {txt_path}")


def main():
    parser = argparse.ArgumentParser(description='完整简历重构工具')
    parser.add_argument('--resume', '-r', required=True, help='简历文件路径')
    parser.add_argument('--jd', '-j', help='JD文件路径（可选，带JD会做针对性优化）')
    args = parser.parse_args()
    
    if not os.environ.get('DEEPSEEK_API_KEY'):
        print("❌ 错误：未设置 DEEPSEEK_API_KEY 环境变量")
        return
    
    print("📖 正在读取文件...")
    resume_text = read_file(args.resume)
    jd_text = read_file(args.jd) if args.jd else None
    
    # 尝试加载前面的分析结果
    print("🔍 正在查找已有的诊断和匹配分析结果...")
    diagnosis = load_json('data/last_diagnosis.json')
    match_result = load_json('data/last_match_result.json')
    
    if diagnosis:
        print("  ✅ 找到了诊断结果，将基于诊断进行优化")
    if match_result:
        print("  ✅ 找到了匹配分析结果，将进行针对性优化")
    
    print("\n🤖 正在调用 DeepSeek 生成优化简历...")
    result = ai_rebuild_resume(resume_text, jd_text, diagnosis, match_result)
    
    print()
    print_rebuild_result(result)
    save_rebuild(result, args.resume)


if __name__ == '__main__':
    main()
