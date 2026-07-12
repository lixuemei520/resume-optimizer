#!/usr/bin/env python3
"""
AI简历优化师 — 统一入口（完整闭环版）

一站式简历优化闭环：
  诊断 → 匹配分析 → STAR改写 → 简历重构 → 导出 → 投递建议

使用方法：
    cd D:\\大三下见习项目
    python skill/resume_optimizer.py
"""

import os
import sys
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
SCRIPTS_DIR = os.path.join(SCRIPT_DIR, 'scripts')
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')


def check_api_key():
    if not os.environ.get('DEEPSEEK_API_KEY'):
        key = input("⚠️  DEEPSEEK_API_KEY 未设置，请输入你的 Key（回车退出）：").strip()
        if not key:
            print("❌ 已退出")
            return False
        os.environ['DEEPSEEK_API_KEY'] = key
    return True


def run_script(script_name, args):
    script_path = os.path.join(SCRIPTS_DIR, script_name)
    cmd = [sys.executable, script_path] + args
    result = subprocess.run(cmd, env={**os.environ}, cwd=PROJECT_ROOT)
    return result.returncode


def prompt_file(text, default=None):
    hint = f"（回车默认: {default}）" if default else ""
    path = input(f"  {text} {hint}: ").strip()
    return path or default or ""


def func_diagnosis():
    """① 简历独立诊断"""
    print("\n" + "=" * 56)
    print("  🔧 ① 简历独立诊断")
    print("=" * 56)
    resume = prompt_file("简历文件路径", "data/sample_resume.txt")
    if not resume:
        return
    run_script("resume_diagnosis.py", ["--resume", resume])
    input("\n按回车返回主菜单...")


def func_match():
    """② 岗位匹配分析"""
    print("\n" + "=" * 56)
    print("  🔧 ② 岗位匹配度分析")
    print("=" * 56)
    resume = prompt_file("简历文件路径", "data/sample_resume.txt")
    jd = prompt_file("JD文件路径", "data/sample_jd.txt")
    if not resume or not jd:
        return
    run_script("match_analysis.py", ["--resume", resume, "--jd", jd])
    input("\n按回车返回主菜单...")


def func_star():
    """③ STAR改写"""
    print("\n" + "=" * 56)
    print("  🔧 ③ 经历STAR改写")
    print("=" * 56)
    exp = prompt_file("经历描述文件路径", "data/sample_experience.txt")
    if not exp:
        return
    run_script("star_rewrite.py", ["--input", exp])
    input("\n按回车返回主菜单...")


def func_rebuild():
    """④ 简历重构"""
    print("\n" + "=" * 56)
    print("  🔧 ④ 完整简历优化")
    print("=" * 56)
    print("  将基于已有的诊断和匹配分析结果生成优化版简历")
    resume = prompt_file("简历文件路径", "data/sample_resume.txt")
    if not resume:
        return
    has_jd = input("  是否有目标JD？（y/n，默认n）: ").strip().lower() == 'y'
    jd = prompt_file("JD文件路径", "data/sample_jd.txt") if has_jd else None
    
    args = ["--resume", resume]
    if jd:
        args += ["--jd", jd]
    run_script("resume_rebuilder.py", args)
    input("\n按回车返回主菜单...")


def func_export():
    """⑤ 导出"""
    print("\n" + "=" * 56)
    print("  🔧 ⑤ 导出优化简历")
    print("=" * 56)
    name = input("  导出文件名（默认: 我的优化简历.md）: ").strip() or "我的优化简历.md"
    run_script("exporter.py", ["--output", name])
    input("\n按回车返回主菜单...")


def func_advice():
    """⑥ 投递建议"""
    print("\n" + "=" * 56)
    print("  🔧 ⑥ 投递建议")
    print("=" * 56)
    print("  输入方式：")
    print("    1. 直接传入简历 + JD")
    print("    2. 基于上次匹配分析结果")
    choice = input("  请输入编号（默认1）: ").strip()
    
    if choice == "2":
        run_script("advice_generator.py", ["--match-file", "data/last_match_result.json"])
    else:
        resume = prompt_file("简历文件路径", "data/sample_resume.txt")
        jd = prompt_file("JD文件路径", "data/sample_jd.txt")
        if not resume or not jd:
            return
        run_script("advice_generator.py", ["--resume", resume, "--jd", jd])
    
    input("\n按回车返回主菜单...")


def func_full_pipeline():
    """完整六步闭环"""
    print("\n" + "=" * 56)
    print("  🔧 完整简历优化闭环")
    print("=" * 56)
    print()
    print("  ┌────────────────────────────────────────────┐")
    print("  │  诊断 → 匹配 → STAR改写 → 重构 → 导出 → 建议  │")
    print("  └────────────────────────────────────────────┘")
    print()
    print("  你只需提供简历和JD，系统自动完成全部流程")
    print()
    
    resume = prompt_file("简历文件路径", "data/sample_resume.txt")
    if not resume:
        return
    jd = prompt_file("JD文件路径", "data/sample_jd.txt")
    if not jd:
        return
    
    steps = [
        ("STEP 1/6", "简历独立诊断", "resume_diagnosis.py", ["--resume", resume]),
        ("STEP 2/6", "岗位匹配分析", "match_analysis.py", ["--resume", resume, "--jd", jd]),
        ("STEP 3/6", "经历STAR改写", None, None),
        ("STEP 4/6", "简历重构", "resume_rebuilder.py", ["--resume", resume, "--jd", jd]),
        ("STEP 5/6", "导出优化简历", "exporter.py", ["--output", "优化简历_完整版.md"]),
        ("STEP 6/6", "投递建议", "advice_generator.py", ["--match-file", "data/last_match_result.json"]),
    ]
    
    for step_num, step_name, script, args_list in steps:
        print(f"\n{'─' * 56}")
        print(f"  {step_num}：{step_name}")
        print(f"{'─' * 56}")
        
        if script is None:
            # STEP 3: STAR改写是可选的
            exp = input(f"\n  经历描述文件路径（回车跳过此步）: ").strip()
            if exp:
                run_script("star_rewrite.py", ["--input", exp])
            else:
                print("  ⏭️  已跳过")
        else:
            ret = run_script(script, args_list)
            if ret != 0:
                print(f"\n  ❌ {step_name} 失败，中断流程")
                input("按回车返回主菜单...")
                return
    
    print(f"\n{'=' * 56}")
    print("  ✅ 全流程完成！")
    print(f"{'=' * 56}")
    print()
    print("  你可以在以下位置找到产出物：")
    print(f"  📊 诊断报告: data/last_diagnosis.json")
    print(f"  📊 匹配分析: data/last_match_result.json")
    print(f"  📄 优化简历: data/优化简历_完整版.md")
    print(f"  💡 投递建议: data/advice_result.json")
    
    input("\n按回车返回主菜单...")


def print_banner():
    banner = """
╔══════════════════════════════════════════════╗
║         AI 简历优化师 (完整闭环版)             ║
║                                              ║
║   诊断 → 匹配 → STAR改写 → 重构 → 导出 → 建议  ║
║                                              ║
║   AI 个人系统实践 · 课程作品                   ║
╚══════════════════════════════════════════════╝
"""
    print(banner)


def main():
    print_banner()
    if not check_api_key():
        return
    
    while True:
        print()
        print("  ┌──── 功能菜单 ────────────────────────────┐")
        print("  │  ① 简历独立诊断                          │")
        print("  │  ② 岗位匹配度分析                        │")
        print("  │  ③ 经历STAR改写                          │")
        print("  │  ④ 完整简历优化（重构）                  │")
        print("  │  ⑤ 导出优化简历                          │")
        print("  │  ⑥ 投递建议                              │")
        print("  │                                          │")
        print("  │  ▶ 完整六步闭环（①→②→③→④→⑤→⑥一键跑完）  │")
        print("  │                                          │")
        print("  │  0. 退出                                 │")
        print("  └──────────────────────────────────────────┘")
        print()
        
        choice = input("  请输入编号: ").strip()
        
        if choice == "①" or choice == "1":
            func_diagnosis()
        elif choice == "②" or choice == "2":
            func_match()
        elif choice == "③" or choice == "3":
            func_star()
        elif choice == "④" or choice == "4":
            func_rebuild()
        elif choice == "⑤" or choice == "5":
            func_export()
        elif choice == "⑥" or choice == "6":
            func_advice()
        elif "闭环" in choice or "完整" in choice or "一键" in choice:
            func_full_pipeline()
        elif choice == "0":
            print("\n  👋 再见！")
            break
        else:
            print("\n  ❌ 无效输入")


if __name__ == '__main__':
    main()
