# AI简历优化师

> AI 个人系统实践 · 课程作品
> 作者：李雪梅
> 选题：AI简历优化师

---

## 项目简介

AI简历优化师是一个**完整的简历优化闭环系统**，从诊断简历质量、匹配目标岗位、优化经历描述、重构完整简历、导出可用文件到投递建议，一站式完成。

**一句话**：投简历之前，先让AI帮你全面诊断和优化。

## 功能

| # | 功能 | 说明 |
|---|------|------|
| ① | **简历独立诊断** | 不看JD，先给简历打分：结构、量化、ATS兼容性、动词强度、STAR结构 |
| ② | **岗位匹配度分析** | 简历 vs JD，AI做语义级别匹配，输出评分+差距分析+改进建议 |
| ③ | **经历STAR改写** | 大白话 → STAR法则专业表达，AI自动提取关键细节 |
| ④ | **简历重构** | 综合诊断+匹配+STAR结果，AI生成一版完整的优化简历 |
| ⑤ | **导出** | 优化后的简历导出为 Markdown 文件 |
| ⑥ | **投递建议** | 根据匹配结果，给出"现在投"还是"准备后投"两套方案 |

## 完整闭环流程

```
① 简历诊断 ──→ 诊断报告（5维度评分）
     │
② 匹配分析 ──→ 匹配报告（评分/匹配项/缺失项）
     │
③ STAR改写 ──→ 优化表述（可选）
     │
④ 简历重构 ──→ 完整优化版简历
     │
⑤ 导出 ──→ 可用的 .md 文件
     │
⑥ 投递建议 ──→ 两套方案对比
```

## AI核心价值

所有功能**都调用 DeepSeek 大模型**，没有AI无法实现：

| 功能 | 无AI时 | 有AI时 |
|------|--------|--------|
| 简历诊断 | 只能检查格式（一页？PDF？） | 能从语义上评估结构、量化、ATS、动词、STAR |
| 匹配分析 | 关键词硬匹配（Matplotlib≠Tableau算匹配失败） | 理解"Python可视化库"和"Tableau"都是可视化工具 |
| STAR改写 | 套固定模板（替换"负责"为"主导"） | 从大白话中提取关键细节，推理补充合理信息 |
| 简历重构 | 按规则替换关键词 | 综合多份分析结果，结构化重写整份简历 |
| 投递建议 | "匹配率高就投" | 综合判断差距大小和可弥补性，给个性化方案 |

## 快速开始

### 前提条件

- Python 3.8+
- DeepSeek API Key（免费申请：https://platform.deepseek.com）

### 1. 设置API Key

```bash
export DEEPSEEK_API_KEY=sk-你的key
```

### 2. 运行统一入口

```bash
python skill/resume_optimizer.py
```

选择菜单：

- **1~6** — 单独运行某个功能
- **▶ 完整六步闭环** — 一键跑完全部流程

### 3. 也可以单独运行

```bash
# 简历诊断（不看JD）
python skill/scripts/resume_diagnosis.py --resume data/简历.txt

# 匹配分析
python skill/scripts/match_analysis.py --resume data/简历.txt --jd data/JD.txt

# STAR改写
python skill/scripts/star_rewrite.py --input data/经历描述.txt

# 简历重构
python skill/scripts/resume_rebuilder.py --resume data/简历.txt --jd data/JD.txt

# 导出
python skill/scripts/exporter.py --output 我的优化简历.md

# 投递建议
python skill/scripts/advice_generator.py --resume data/简历.txt --jd data/JD.txt
```

## 项目结构

```
D:\大三下见习项目\
├── skill/
│   ├── resume_optimizer.py        # 统一入口（六步菜单）
│   ├── SKILL.md                   # Hermes Agent Skill 定义
│   ├── scripts/
│   │   ├── resume_diagnosis.py    # ① 简历独立诊断
│   │   ├── match_analysis.py      # ② 岗位匹配分析
│   │   ├── star_rewrite.py        # ③ 经历STAR改写
│   │   ├── resume_rebuilder.py    # ④ 简历重构
│   │   ├── exporter.py            # ⑤ 导出
│   │   └── advice_generator.py    # ⑥ 投递建议
│   └── references/
│       ├── usage_guide.md         # 详细使用说明
│       ├── star_template.md       # STAR法则模板
│       └── skill_terms.md         # 技能术语对照表
├── data/                          # 测试数据 & 运行输出
├── tests/
│   └── test_record.md             # 测试记录
├── iteration/
│   └── iteration_log.md           # 迭代升级说明（4轮）
└── README.md                      # 本文件
```

## 数据示例

| 文件 | 内容 |
|------|------|
| `data/sample_resume.txt` | 数据科学专业学生简历（3个项目经历） |
| `data/sample_jd.txt` | 数据分析师实习生JD |
| `data/sample_experience.txt` | 大白话经历描述（电商用户分析） |

你可以用自己真实的简历和JD替换这些文件。

## 技术栈

- **语言**：Python 3
- **AI模型**：DeepSeek Chat（deepseek-chat）
- **依赖**：requests（仅此一个第三方库）
- **运行环境**：命令行 / Hermes Agent

## 测试结果摘要

| 测试项 | 结果 |
|--------|------|
| 简历诊断评分 | 可对简历进行5维度AI诊断 |
| 匹配度评分 | 64%（模拟简历 vs 模拟JD） |
| STAR改写效果 | 大白话→80-150字专业表达 |
| 简历重构 | 生成完整优化版简历 + 修改说明 |
| 导出 | 生成 .md 文件 |
| 投递建议等级 | 建议投递（准备7天后） |

详细测试记录见 `tests/test_record.md`。

## 迭代历程

| 迭代 | 核心改进 | 效果 |
|------|---------|------|
| v1.0 | 关键词匹配（初始版） | 评分39% |
| v1.1 | AI语义分析 + 加权计分 | 评分64% |
| v1.2 | 统一入口 + 数据流转 | 体验优化 |
| v1.3 | 全流程数据自动传递 | 简历和JD只需输入1次 |
| v1.4 | 六步闭环体系（诊断+重构+导出） | 从"工具"变为"产品" |

详细迭代记录见 `iteration/iteration_log.md`。
