"""
岗位匹配度分析工具（AI增强版）

AI 核心价值：
  传统方法只能做关键词匹配（如"Python"对"Python"），
  无法理解语义层面的技能差异（如"用Pandas处理10万条数据"=掌握了数据分析能力）。
  本工具通过 DeepSeek 大模型进行语义级别匹配分析，
  能识别出"表述不同但实质匹配"和"表述相同但实质不匹配"的情况。

使用方法：
    export DEEPSEEK_API_KEY=sk-xxxxx
    python match_analysis.py --resume <简历文件路径> --jd <JD文件路径>
"""

import argparse
import os
import re
import json
import requests

# 项目根目录（脚本位于 skill/scripts/，向上3层到项目根）
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ========== 权重配置 ==========
# 技术技能：高权重
TECH_SKILLS = {
    'python', 'sql', 'excel', 'tableau', 'power bi', 'powerbi', 'finebi',
    'r', 'spss', 'sas', 'matlab', 'vba',
    'pandas', 'numpy', 'matplotlib', 'seaborn', 'scikit-learn', 'scikitlearn',
    'tensorflow', 'pytorch', 'hadoop', 'spark', 'hive', 'flink',
    'mysql', 'postgresql', 'mongodb', 'redis',
    'docker', 'kubernetes', 'git', 'linux', 'aws', 'aliyun',
    'flask', 'django', 'spring', 'vue', 'react',
    'etl', 'ab测试', 'a/b测试', '用户画像', '漏斗分析', '留存分析',
    '回归分析', '聚类分析', '时间序列', '假设检验',
    '数据挖掘', '机器学习', '深度学习', '数据建模',
    '数据可视化', '数据分析', '数据清洗', '数据采集',
}

# 软素质：低权重
SOFT_SKILLS = {
    '沟通能力', '沟通协作', '团队协作', '团队合作',
    '逻辑思维', '逻辑分析',
    '业务理解', '业务洞察',
    '项目管理', '需求分析',
    '文档能力', '报告能力', '写作能力',
}

TECH_WEIGHT = 2.0
SOFT_WEIGHT = 0.5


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


def ai_analyze_match(resume_text, jd_text):
    """使用 DeepSeek 进行语义级别的匹配分析"""
    system_prompt = """你是一位资深的简历优化师和招聘专家。
你的任务是对简历和目标岗位JD进行深度匹配分析，输出JSON格式的结果。

分析要求：
1. 从语义层面理解技能（不要只看关键词，要看实质能力）
2. 区分"技术技能"和"软素质"
3. 识别"表述不同但实质匹配"的情况（如简历写"用Pandas做数据分析"=掌握Python数据分析）
4. 识别"看似匹配但实质不够"的情况（如只写过SQL查询vs需要SQL性能优化）

请严格按以下JSON格式输出，不要多余文字：
{
  "matched_tech": ["技能1", "技能2"],
  "matched_soft": ["技能1"],
  "partial_matched": [{"jd_skill": "JD要求的技能", "resume_skill": "简历中相关的技能", "note": "差异说明"}],
  "missing_tech": ["缺失的技术技能1"],
  "missing_soft": ["缺失的软素质1"],
  "tech_score": 0-100,
  "soft_score": 0-100,
  "overall_score": 0-100,
  "gap_analysis": "核心差距分析（50字以内）",
  "top_suggestions": ["建议1", "建议2", "建议3"]
}
"""

    user_prompt = f"""
【简历内容】
{resume_text}

【目标岗位JD】
{jd_text}

请进行语义级别的匹配分析，输出JSON格式结果。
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


def calculate_weighted_score(ai_result):
    """
    根据权重计算最终匹配度分数
    技术技能权重 ×2，软素质权重 ×0.5
    """
    tech_matched = len(ai_result.get("matched_tech", []))
    tech_missing = len(ai_result.get("missing_tech", []))
    tech_total = tech_matched + tech_missing
    
    soft_matched = len(ai_result.get("matched_soft", []))
    soft_missing = len(ai_result.get("missing_soft", []))
    soft_total = soft_matched + soft_missing
    
    if tech_total > 0 or soft_total > 0:
        # 加权计算
        weighted_matched = tech_matched * TECH_WEIGHT + soft_matched * SOFT_WEIGHT
        weighted_total = tech_total * TECH_WEIGHT + soft_total * SOFT_WEIGHT
        weighted_score = round(weighted_matched / weighted_total * 100)
    else:
        weighted_score = ai_result.get("overall_score", 0)
    
    return weighted_score


def save_match_result(resume_text, jd_text, ai_result, final_score, resume_path, jd_path):
    """保存匹配分析结果到 JSON 文件，供其他功能调用"""
    output_dir = os.path.join(PROJECT_ROOT, 'data')
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, 'last_match_result.json')
    
    save_data = {
        "resume_text": resume_text,
        "jd_text": jd_text,
        "resume_file": resume_path,
        "jd_file": jd_path,
        "match_result": ai_result,
        "final_score": final_score,
        "generated_at": __import__('datetime').datetime.now().isoformat()
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)
    
    print(f"  💾 匹配结果已保存: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='岗位匹配度分析工具（AI增强版）')
    parser.add_argument('--resume', '-r', required=True, help='简历文件路径')
    parser.add_argument('--jd', '-j', required=True, help='JD文件路径')
    args = parser.parse_args()
    
    # 检查API Key
    if not os.environ.get('DEEPSEEK_API_KEY'):
        print("❌ 错误：未设置 DEEPSEEK_API_KEY 环境变量")
        print("   请先执行：export DEEPSEEK_API_KEY=sk-你的key")
        return
    
    print("🔍 正在读取文件...")
    resume_text = read_file(args.resume)
    jd_text = read_file(args.jd)
    
    print("🤖 正在调用 DeepSeek 进行 AI 语义匹配分析...")
    print("   （这一步需要几秒钟，因为是大模型在分析）\n")
    ai_result = ai_analyze_match(resume_text, jd_text)
    
    # 加权计分
    final_score = calculate_weighted_score(ai_result)
    
    # ── 输出报告（用户友好版）──
    
    # 一句话结论
    if final_score >= 70:
        match_level = "匹配度不错"
        level_icon = "✅"
        advice = "推荐投递，你的技能框架和JD基本对得上"
        one_thing = "面试前重点准备JD里提到的业务场景"
    elif final_score >= 40:
        match_level = "部分匹配"
        level_icon = "🟡"
        advice = "可以投，但差距明显，建议先补再投"
        one_thing = "最优先补的1项：" + (ai_result.get("top_suggestions", ["看看差距分析"])[0][:40])
    else:
        match_level = "匹配度偏低"
        level_icon = "🔴"
        advice = "差距较大，建议重点补充后再投"
        one_thing = "最优先补的1项：" + (ai_result.get("top_suggestions", ["看看差距分析"])[0][:40])
    
    gap = ai_result.get('gap_analysis', '')
    tech_matched = ai_result.get("matched_tech", [])
    tech_missing = ai_result.get("missing_tech", [])
    suggestions = ai_result.get("top_suggestions", [])
    partial = ai_result.get("partial_matched", [])
    
    print()
    print("╔" + "═" * 56 + "╗")
    print(f"║  {level_icon} 岗位匹配度：{final_score}% — {match_level}" + " " * max(0, 20 - len(match_level)) + "║")
    print("║" + " " * 58 + "║")
    print(f"║  一句话：{advice}" + " " * max(0, 47 - len(advice)) + "║")
    if gap:
        print(f"║  {gap[:55]}")
    print("║" + " " * 58 + "║")
    print(f"║  🔴 {one_thing}")
    print("╚" + "═" * 56 + "╝")
    print()
    
    # 匹配项 vs 缺失项（并排对比）
    print("─" * 56)
    print("  你有的 vs JD要的")
    print("─" * 56)
    print()
    
    max_items = max(len(tech_matched), len(tech_missing), 1)
    print(f"  {'你有（已匹配）':<28} {'JD要求（你还没有）':<28}")
    print(f"  {'─'*25} {'─'*25}")
    for i in range(max_items):
        left = tech_matched[i] if i < len(tech_matched) else ""
        right = tech_missing[i] if i < len(tech_missing) else ""
        # 限制宽度
        left_display = left[:25] if len(left) > 25 else left
        right_display = ("❌ " + right)[:25] if right else ""
        print(f"  ✅ {left_display:<23} {right_display:<28}")
    
    if not tech_matched:
        print("  （没有完全匹配的技能）")
    print()
    
    # 表述需优化项（before → after 格式）
    if partial:
        print("─" * 56)
        print("  表述差异（你的现有能力 vs JD的表述）")
        print("─" * 56)
        print()
        for item in partial[:3]:  # 最多显示3个
            jd_skill = item.get("jd_skill", "")
            resume_skill = item.get("resume_skill", "")
            note = item.get("note", "")[:40]
            print(f"  JD要求：{jd_skill}")
            print(f"  你有：   {resume_skill}")
            if note:
                print(f"  差异：   {note}")
            print()
    
    # 改进建议（带预估时间）
    if suggestions:
        print("─" * 56)
        print("  改进建议（按投入产出排序）")
        print("─" * 56)
        print()
        
        time_estimates = [
            "3天可搞定",
            "1周可搞定",
            "需要长期积累",
        ]
        for i, s in enumerate(suggestions, 1):
            est = time_estimates[min(i-1, len(time_estimates)-1)]
            print(f"  第{i}步  {s}")
            print(f"       ⏱ {est}")
            print()
    
    print("=" * 56)
    print(f"  {level_icon} 结论：{match_level}（{final_score}%），{advice[:35]}")
    print("=" * 56)
    print()
    print("  📌 以上分析由 DeepSeek AI 进行语义理解后生成")
    print("     投不投、改不改，最终决定由你来做")
    
    # 保存结果供其他功能调用
    save_match_result(resume_text, jd_text, ai_result, final_score, args.resume, args.jd)


if __name__ == '__main__':
    main()
