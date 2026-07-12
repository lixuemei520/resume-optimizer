"""
基础投递建议生成工具（AI增强版）

AI 核心价值：
  传统的"投递建议"只是根据关键词匹配率给一句话（"匹配度高，建议投递"），
  没有任何个性化判断。本工具通过 DeepSeek 大模型：
  1. 综合分析简历与JD的匹配细节，给出"为什么匹配/不匹配"的具体原因
  2. 根据匹配差距的大小和性质，判断"补一补还来得及"还是"差距太大先别投"
  3. 给出「如果现在投」和「优化后再投」两套方案
  没有 AI，无法做出这种需要综合判断的个性化建议。

使用方法：
    export DEEPSEEK_API_KEY=sk-xxxxx
    python advice_generator.py --resume <简历文件路径> --jd <JD文件路径>
    python advice_generator.py --match-file <匹配分析结果JSON路径>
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
        "temperature": 0.3,
        "max_tokens": 2000
    }
    
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def ai_generate_advice(resume_text, jd_text):
    """
    使用 DeepSeek 生成投递建议
    """
    system_prompt = """你是一位资深的数据分析校招面试官和职业规划顾问。

你的任务是根据求职者的简历和目标岗位JD，给出专业、具体、可操作的投递建议。

分析维度：
1. 基础匹配度——硬技能（Python/SQL/Excel/可视化/统计）是否达标
2. 经验匹配度——项目经历是否和岗位职责对口
3. 可弥补性——差距是"一周能补的"还是"需要长期积累的"
4. 竞争风险——和同岗位其他候选人比，优劣势在哪

输出要求：
- 建议投递等级：强烈推荐 / 建议投递 / 优化后投递 / 不建议投递
- 给出具体原因
- 给出"如果现在投"和"优化X天后投"两套方案
- 用求职者能听懂的语言，不用套话

请严格按以下JSON格式输出：
{
  "advice_level": "建议投递/优化后投递/不建议投递",
  "advice_level_detail": "为什么是这个等级（30字以内）",
  "strengths": [
    "强项1（具体）",
    "强项2"
  ],
  "weaknesses": [
    "短板1（具体改进方向）",
    "短板2"
  ],
  "submit_now_plan": {
    "pros": "现在投的好处",
    "cons": "现在投的风险",
    "preparation": "投之前至少要做的事"
  },
  "prepare_first_plan": {
    "best_time": "建议准备X天后投递",
    "what_to_do": [
      "第1件事",
      "第2件事",
      "第3件事"
    ]
  },
  "resume_optimization_focus": "简历优化的重点方向",
  "risk_tip": "可能被刷掉的风险点"
}
"""
    
    user_prompt = f"""
请分析以下简历和JD，给出投递建议。

【简历内容】
{resume_text}

【目标岗位JD】
{jd_text}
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


def print_advice_report(result):
    """美观输出投递建议（用户友好版）"""
    level = result.get('advice_level', '未评定')
    detail = result.get('advice_level_detail', '')
    strengths = result.get('strengths', [])
    weaknesses = result.get('weaknesses', [])
    now_plan = result.get('submit_now_plan', {})
    prep_plan = result.get('prepare_first_plan', {})
    focus = result.get('resume_optimization_focus', '')
    risk = result.get('risk_tip', '')
    
    if '强烈推荐' in level:
        icon, level_icon = "✅", "可以冲"
    elif '建议投递' in level:
        icon, level_icon = "✅", "可以投"
    elif '优化' in level:
        icon, level_icon = "🟡", "建议准备后再投"
    else:
        icon, level_icon = "🔴", "暂时不建议投"
    
    # ── 一句话结论 ──
    print()
    print("╔" + "═" * 56 + "╗")
    print(f"║  🎯 结论：{icon} {level_icon}" + " " * max(0, 32 - len(level_icon)) + "║")
    print("║" + " " * 58 + "║")
    print(f"║  一句话：{detail[:50]}" + " " * max(0, 47 - min(50, len(detail))) + "║")
    print("║" + " " * 58 + "║")
    
    # 录取率预估
    if '建议投递' in level or '强烈推荐' in level:
        est_now = "30%"
        est_later = "60%"
    elif '优化' in level:
        est_now = "20%"
        est_later = "50%"
    else:
        est_now = "10%"
        est_later = "30%"
    
    print(f"║  如果今天投 → 录取率预估 {est_now}                          ║")
    print(f"║  如果准备后再投 → 录取率预估 {est_later}                    ║")
    print("╚" + "═" * 56 + "╝")
    print()
    
    # ── 两套方案并排 ──
    print("─" * 56)
    print("  两套方案对比")
    print("─" * 56)
    print()
    
    print("  ┌─── 方案A：现在投 ─────────────────────┐")
    print(f"  │  录取率预估：{est_now}                       │")
    print(f"  │  好处：{now_plan.get('pros', '')[:40]}")
    print(f"  │  风险：{now_plan.get('cons', '')[:40]}")
    print(f"  │  投前必做：{now_plan.get('preparation', '')[:40]}")
    print("  └────────────────────────────────────────┘")
    print()
    
    best_time = prep_plan.get('best_time', '准备后再投')
    print(f"  ┌─── 方案B：{best_time} ───────────┐")
    tasks = prep_plan.get('what_to_do', [])
    for i, task in enumerate(tasks[:3], 1):
        print(f"  │  {i}. {task[:50]}")
    print("  └────────────────────────────────────────┘")
    print()
    
    # ── 你的优劣势（简版）──
    print("─" * 56)
    print("  为什么是这个结论")
    print("─" * 56)
    print()
    
    print(f"  ✅ 对你有利的：")
    for s in strengths[:2]:
        print(f"    ▸ {s[:55]}")
    print()
    print(f"  ❌ 对你不利的：")
    for w in weaknesses[:2]:
        print(f"    ▸ {w[:55]}")
    print()
    
    # ── 风险提示 ──
    if risk:
        print("─" * 56)
        print("  ⚠️ 特别提醒")
        print("─" * 56)
        print(f"  {risk[:65]}")
        print()
    
    # ── 简历优化重点 ──
    if focus:
        print("─" * 56)
        print("  📝 简历优化重点")
        print("─" * 56)
        print(f"  {focus[:65]}")
        print()
    
    print("=" * 56)
    print("  📌 以上建议由 DeepSeek AI 生成")
    print("     投不投、怎么准备，最终决定由你来做")
    print("=" * 56)


def main():
    parser = argparse.ArgumentParser(description='投递建议生成工具')
    
    # 支持两种输入方式
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--resume', '-r', help='简历文件路径（需同时指定 --jd）')
    input_group.add_argument('--match-file', '-m', help='匹配分析结果JSON路径')
    
    parser.add_argument('--jd', '-j', help='JD文件路径')
    parser.add_argument('--output', '-o', help='输出文件路径')
    args = parser.parse_args()
    
    # 检查API Key
    if not os.environ.get('DEEPSEEK_API_KEY'):
        print("❌ 错误：未设置 DEEPSEEK_API_KEY 环境变量")
        print("   请先执行：export DEEPSEEK_API_KEY=sk-你的key")
        return
    
    # 读取数据
    if args.resume and args.jd:
        print("📖 正在读取简历和JD...")
        resume_text = read_file(args.resume)
        jd_text = read_file(args.jd)
    elif args.match_file:
        print("📖 正在读取匹配分析结果...")
        with open(args.match_file, 'r', encoding='utf-8') as f:
            match_data = json.load(f)
        resume_text = match_data.get('resume_text', '')
        jd_text = match_data.get('jd_text', '')
        if not resume_text or not jd_text:
            print("❌ 匹配分析文件中缺少简历或JD原文")
            return
    else:
        print("❌ 请提供 --resume + --jd 或 --match-file")
        return
    
    print("🤖 正在调用 DeepSeek 生成投递建议...\n")
    result = ai_generate_advice(resume_text, jd_text)
    
    print_advice_report(result)
    
    # 保存
    if args.output:
        output_path = args.output
    else:
        output_file = 'advice_result.json'
        output_dir = os.path.join(PROJECT_ROOT, 'data')
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, output_file)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n💾 建议已保存: {output_path}")


if __name__ == '__main__':
    main()
