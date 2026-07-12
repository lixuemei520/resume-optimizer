"""
简历独立诊断工具（AI增强版）

AI 核心价值：
  传统简历诊断只能做格式检查（页数、字体、段落长度）。
  本工具通过 DeepSeek 大模型，能从语义层面评估：
  1. 结构完整性——是否包含了HR关注的关键区块
  2. 量化程度——每条经历是否有数据支撑
  3. ATS 兼容性——是否会被自动筛选系统误判
  4. 动词强度——是否使用了强动词，还是满篇"负责、参与"
  5. STAR 结构——经历描述是否具备STAR要素
  没有 AI，无法做出这种需要综合判断的语义级诊断。

使用方法：
    export DEEPSEEK_API_KEY=sk-xxxxx
    python resume_diagnosis.py --resume <简历文件路径>
"""

import argparse
import os
import re
import json
import requests

# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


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
        "temperature": 0.3,
        "max_tokens": 2000
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def ai_diagnose_resume(resume_text):
    """
    使用 DeepSeek 进行简历独立诊断（不依赖JD）
    """
    system_prompt = """你是一位专业的HR和简历优化专家。

请对以下简历进行全方位诊断评估，从5个维度打分（1-10分）：

1. **结构完整性**：是否有标准区块（个人信息、教育背景、技能、项目经历、实习经历）
2. **量化程度**：经历描述是否用数据说话（数据量、提升百分比、覆盖人数等）
3. **ATS兼容性**：是否有清晰的区块标题、无表格/图片、无页眉页脚干扰
4. **动词强度**：是否使用强动词（构建/优化/设计/实现/主导），还是弱动词（负责/参与/协助）
5. **STAR结构**：每条经历是否具备S/T/A/R要素

每个维度给出评分和具体改进建议。

请严格按以下JSON格式输出：
{
  "overall_score": 0-100,
  "dimensions": {
    "结构完整性": {"score": 0-10, "detail": "分析", "suggestion": "改进建议"},
    "量化程度": {"score": 0-10, "detail": "分析", "suggestion": "改进建议"},
    "ATS兼容性": {"score": 0-10, "detail": "分析", "suggestion": "改进建议"},
    "动词强度": {"score": 0-10, "detail": "分析", "suggestion": "改进建议"},
    "STAR结构": {"score": 0-10, "detail": "分析", "suggestion": "改进建议"}
  },
  "top_issues": ["最严重的问题1", "最严重的问题2", "最严重的问题3"],
  "quick_wins": ["最容易改的3个问题"]
}
"""
    user_prompt = f"""
请诊断以下简历：

{resume_text}
"""
    result = call_deepseek(system_prompt, user_prompt)
    
    # 健壮的JSON解析
    # 1. 尝试直接解析
    result = result.strip()
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        pass
    
    # 2. 尝试提取代码块中的JSON
    code_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', result)
    if code_match:
        try:
            return json.loads(code_match.group(1).strip())
        except json.JSONDecodeError:
            pass
    
    # 3. 尝试提取花括号对（从最外层开始）
    brace_match = re.search(r'\{[\s\S]*\}', result)
    if brace_match:
        raw = brace_match.group()
        # 移除尾随逗号等常见问题
        raw = re.sub(r',\s*}', '}', raw)
        raw = re.sub(r',\s*\]', ']', raw)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
    
    # 4. 如果都不行，打印原始结果帮助调试
    print(f"⚠️  AI 返回解析失败，原始结果：\n{result[:500]}")
    raise ValueError("无法解析AI返回结果，请重试")


def print_diagnosis_report(result):
    """美观输出诊断报告（用户友好版）"""
    overall = result.get('overall_score', 0)
    
    # ── 一句话结论 ──
    print()
    print("╔" + "═" * 56 + "╗")
    print("║  📋 一句话诊断" + " " * 41 + "║")
    print("║" + " " * 58 + "║")
    
    if overall >= 70:
        tag = "您的简历质量不错，"
        weakness_hint = "但还有提升空间，往下看具体建议"
        top_issue = "最该做的1件事：补齐量化数据"
    elif overall >= 40:
        tag = "您的简历有提升空间，"
        weakness_hint = "主要卡在2个地方"
        top_issue = "最该做的1件事：替换弱动词为强动词"
    else:
        tag = "您的简历需要较大改进，"
        weakness_hint = "结构和格式都需要调整"
        top_issue = "最该做的1件事：重新组织简历结构"
    
    print(f"║  {tag}")
    print(f"║  {weakness_hint}")
    print("║" + " " * 58 + "║")
    
    # 找出最低分的2个维度
    dims = result.get('dimensions', {})
    sorted_dims = sorted(dims.items(), key=lambda x: x[1].get('score', 0))
    worst_two = sorted_dims[:2]
    
    for name, data in worst_two:
        score = data.get('score', 0)
        detail = data.get('detail', '')[:45]
        print(f"║  ❌ {name} {score}/10 — {detail}")
    
    if len(sorted_dims) > 2:
        best = sorted_dims[-1]
        print(f"║  ✅ {best[0]} {best[1].get('score', 0)}/10 — 没问题")
    
    print("║" + " " * 58 + "║")
    print(f"║  🔴 {top_issue}")
    print("╚" + "═" * 56 + "╝")
    print()
    
    # ── 逐项分析 ──
    print("─" * 56)
    print("  逐项分析")
    print("─" * 56)
    print()
    
    dim_labels = {
        "动词强度": ("🔧", "动词强度"),
        "量化程度": ("📊", "量化程度"),
        "结构完整性": ("📐", "结构完整性"),
        "ATS兼容性": ("🖥️", "ATS兼容性"),
        "STAR结构": ("📝", "STAR结构"),
    }
    
    dim_weakness_map = {
        "动词强度": [
            ('"使用Python分析数据"', '"搭建RFM模型识别15%高价值用户"'),
            ('"负责活动宣传"', '"主导3场活动策划"'),
        ],
        "量化程度": [
            ('"分析了评分分布"', '"爬取250部电影，平均分8.5，剧情片占35%"'),
            ('"数据统计"', '"累计输出12份周报，覆盖50+用户指标"'),
        ],
        "结构完整性": [],
        "ATS兼容性": [
            ('括号嵌套："Python（Pandas、NumPy）"', '冒号分隔："Python：Pandas、NumPy"'),
        ],
        "STAR结构": [
            ('只写了"干了什么"', '补一句背景+一句结果，变STAR'),
        ],
    }
    
    for name, (icon, label) in dim_labels.items():
        data = dims.get(name)
        if not data:
            continue
        score = data.get('score', 0)
        score_icon = '⬜' * score + '⬜' * (10 - score)
        detail = data.get('detail', '')[:70]
        suggestion = data.get('suggestion', '')
        
        print(f"{icon} {label}  {score_icon} {score}/10")
        print(f"   原因：{detail}")
        
        before_after_pairs = dim_weakness_map.get(name, [])
        if score < 7 and before_after_pairs:
            for before, after in before_after_pairs[:2]:
                print(f"   → before: {before}")
                print(f"   → after:  {after}")
        
        if score < 7:
            print(f"   ✅ 改成：{suggestion[:60]}")
        print()
    
    # ── 改进优先级 ──
    print("─" * 56)
    print("  改进优先级（从最容易的做起）")
    print("─" * 56)
    print()
    
    # 按分数从低到高排优先级
    sorted_by_score = sorted(dims.items(), key=lambda x: x[1].get('score', 0))
    time_estimates = {
        "动词强度": "30分钟",
        "ATS兼容性": "15分钟",
        "量化程度": "1小时",
        "STAR结构": "2小时",
        "结构完整性": "30分钟",
    }
    
    for i, (name, data) in enumerate(sorted_by_score[:3], 1):
        score = data.get('score', 0)
        est = time_estimates.get(name, "1小时")
        suggestion = data.get('suggestion', '')[:55]
        
        print(f"  优先级 {i}⃣  {name}（{est}）")
        print(f"  before: ", end="")
        if name in dim_weakness_map and dim_weakness_map[name]:
            print(dim_weakness_map[name][0][0])
        else:
            print(suggestion[:40])
        print(f"  after:  {suggestion[:60]}...")
        print()


def save_diagnosis(resume_text, result, resume_path):
    """保存诊断结果，供后续流程使用"""
    output_dir = os.path.join(PROJECT_ROOT, 'data')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'last_diagnosis.json')
    
    save_data = {
        "resume_text": resume_text,
        "resume_file": resume_path,
        "diagnosis": result,
        "generated_at": __import__('datetime').datetime.now().isoformat()
    }
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)
    print(f"  💾 诊断结果已保存: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='简历独立诊断工具')
    parser.add_argument('--resume', '-r', required=True, help='简历文件路径')
    args = parser.parse_args()
    
    if not os.environ.get('DEEPSEEK_API_KEY'):
        print("❌ 错误：未设置 DEEPSEEK_API_KEY 环境变量")
        return
    
    print("📖 正在读取简历...")
    resume_text = read_file(args.resume)
    
    print("🤖 正在调用 DeepSeek 进行简历诊断...\n")
    result = ai_diagnose_resume(resume_text)
    
    print_diagnosis_report(result)
    save_diagnosis(resume_text, result, args.resume)


if __name__ == '__main__':
    main()
