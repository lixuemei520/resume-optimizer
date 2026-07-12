"""
经历 STAR 标准化改写工具（AI增强版）

AI 核心价值：
  传统的"STAR改写"实际上只是套格式模板（把"负责XX"改成"主导XX"），
  无法理解经历中的因果关系和业务价值。
  本工具通过 DeepSeek 大模型进行深度分析：
  1. 从大白话中提取被忽略的关键细节（数据量、工具、成果）
  2. 识别逻辑链：你做了什么 → 为什么这么做 → 带来了什么
  3. 推荐可量化的数据补充方向
  没有 AI，这只是一个花哨的模板套用工具。

使用方法：
    export DEEPSEEK_API_KEY=sk-xxxxx
    python star_rewrite.py --input <经历描述文件路径>
    python star_rewrite.py --input <路径> --output <输出路径>  # 保存结果
"""

import argparse
import os
import re
import json
import requests

# 项目根目录（脚本位于 skill/scripts/，向上3层到项目根）
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read_file(filepath):
    """读取文件内容"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


def call_deepseek(system_prompt, user_prompt):
    """调用 DeepSeek API"""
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
        "max_tokens": 2000
    }
    
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def ai_star_rewrite(original_text):
    """
    使用 DeepSeek 进行 STAR 改写
    
    输出结构化 JSON：
    - original: 原文
    - rewritten: STAR改写结果
    - situation: Situation部分
    - task: Task部分
    - action: Action部分
    - result: Result部分
    - optimization_notes: 改写说明
    - quantification_suggestions: 可进一步量化的建议
    """
    system_prompt = """你是一位资深简历优化专家，精通STAR法则。

请将用户提供的大白话经历描述，改写成STAR法则的专业表达。

要求：
1. 不要编造不存在的信息——如果原文没有明确写S/T/A/R中的某部分，用逻辑推理补充合理的部分，并标注"（推理补充）"
2. Action 部分要写具体工具/方法（如Python Pandas处理10万条数据，用Tableau做可视化）
3. Result 必须有数字（如果原文没有，推荐可以补充什么数据）
4. 动词使用强动词：构建、优化、设计、实现、主导 → 不用"负责、参与、协助"
5. 字数控制在80-150字，适合直接放进简历

请严格按以下JSON格式输出，不要多余文字：
{
  "original": "原文",
  "situation": "Situation部分（背景）",
  "task": "Task部分（任务）",
  "action": "Action部分（行动，含工具/方法）",
  "result": "Result部分（结果，含数据）",
  "star_full": "完整的STAR表述（80-150字）",
  "optimization_notes": [
    "改写说明1",
    "改写说明2"
  ],
  "quantification_suggestions": [
    "可以补充XX数据让结果更有说服力",
    "可以考虑补充XX对比"
  ]
}
"""
    
    user_prompt = f"""
请将以下经历描述改写成STAR格式的简历表达：

{original_text}
"""
    
    result = call_deepseek(system_prompt, user_prompt)
    
    # 健壮的JSON解析
    result = result.strip()
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        pass
    
    code_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', result)
    if code_match:
        try:
            return json.loads(code_match.group(1).strip())
        except json.JSONDecodeError:
            pass
    
    brace_match = re.search(r'\{[\s\S]*\}', result)
    if brace_match:
        raw = brace_match.group()
        raw = re.sub(r',\s*}', '}', raw)
        raw = re.sub(r',\s*\]', ']', raw)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
    
    raise ValueError(f"无法解析AI返回结果\n{result[:300]}")


def print_star_report(result):
    """美观输出STAR改写结果（用户友好版）"""
    original = result.get('original', '')
    star_full = result.get('star_full', '')
    notes = result.get('optimization_notes', [])
    suggestions = result.get('quantification_suggestions', [])
    
    # ── 一句话结论 ──
    print()
    print("╔" + "═" * 56 + "╗")
    print("║  📝 经历改写完成                                ║")
    print("║" + " " * 58 + "║")
    print("║  你的这段经历，用AI换了种说法：                  ║")
    print("║" + " " * 58 + "║")
    print("║  before: 大白话流水账                            ║")
    print("║  after:  STAR专业表达，面试官一眼看到你的贡献    ║")
    print("╚" + "═" * 56 + "╝")
    print()
    
    # ── 对比展示 ──
    print("─" * 56)
    print("  改前 vs 改后")
    print("─" * 56)
    print()
    
    print("  ❌ 原文（大白话）：")
    # 原文缩进换行
    for line in original.split('\n')[:3]:
        print(f"    {line[:60]}")
    print()
    
    print("  ✅ STAR改写版：")
    if star_full:
        for line in star_full.split('\n')[:3]:
            print(f"    {line[:60]}")
    print()
    
    # ── STAR拆解 ──
    print("─" * 56)
    print("  拆开看看（STAR四要素）")
    print("─" * 56)
    print()
    
    for key, label in [('situation', 'S 背景（在什么情况下做的？）'),
                         ('task', 'T 任务（要解决什么问题？') ,
                         ('action', 'A 行动（具体做了什么？用了什么？') ,
                         ('result', 'R 结果（取得了什么效果？') ]:
        value = result.get(key, '')
        if value:
            print(f"  {label}")
            print(f"  {value[:65]}")
            print()
    
    # ── 改写说明 ──
    if notes:
        print("─" * 56)
        print("  AI帮你优化了这些地方")
        print("─" * 56)
        print()
        for i, note in enumerate(notes, 1):
            print(f"  {i}. {note}")
        print()
    
    # ── 量化建议 ──
    if suggestions:
        print("─" * 56)
        print("  如果还想更好，可以补充这些数据")
        print("─" * 56)
        print()
        for i, s in enumerate(suggestions, 1):
            print(f"  {i}. {s}")
        print()
    
    print("=" * 56)
    print("  📌 以上改写由 DeepSeek AI 生成")
    print("     改不改、怎么改，最终决定由你来做")
    print("=" * 56)


def main():
    parser = argparse.ArgumentParser(description='经历 STAR 标准化改写工具')
    parser.add_argument('--input', '-i', required=True, help='经历描述文件路径')
    parser.add_argument('--output', '-o', help='输出文件路径（JSON格式）')
    args = parser.parse_args()
    
    # 检查API Key
    if not os.environ.get('DEEPSEEK_API_KEY'):
        print("❌ 错误：未设置 DEEPSEEK_API_KEY 环境变量")
        print("   请先执行：export DEEPSEEK_API_KEY=sk-你的key")
        return
    
    print("📖 正在读取经历描述...")
    original_text = read_file(args.input)
    
    print("🤖 正在调用 DeepSeek 进行 STAR 改写...")
    print("   （这一步需要几秒钟，因为是大模型在分析）\n")
    
    result = ai_star_rewrite(original_text)
    
    print_star_report(result)
    
    # 保存结果
    if args.output:
        output_path = args.output
    else:
        base_name = os.path.splitext(os.path.basename(args.input))[0]
        output_dir = os.path.join(PROJECT_ROOT, 'data')
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f'star_rewrite_{base_name}.json')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n💾 结果已保存: {output_path}")


if __name__ == '__main__':
    main()
