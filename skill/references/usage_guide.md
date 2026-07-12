# AI简历优化师 — 使用说明

## 前提条件

1. 已配置 DeepSeek API Key（通过 `DEEPSEEK_API_KEY` 环境变量）
2. Python 3.8+

## 推荐方式：统一入口

```bash
cd D:\\大三下见习项目
python skill/resume_optimizer.py
```

然后在菜单中选择功能编号即可运行。推荐选择 **完整六步闭环** 一键完成全流程。

---

## 单项功能说明

### 1. 简历独立诊断

不依赖JD，对简历本身进行5维度质量评分。

```bash
export DEEPSEEK_API_KEY=sk-你的key

# 诊断简历
python skill/scripts/resume_diagnosis.py \
    --resume data/我的简历.txt
```

**输出内容：**
- 综合评分 + 进度条
- 5维度评分和详细分析（结构完整性、量化程度、ATS兼容性、动词强度、STAR结构）
- 最需优先解决的问题（Top 3）
- 最容易改的速赢项（Top 3）

---

### 2. 岗位匹配度分析

分析简历与目标岗位JD的匹配程度。

```bash
# 分析简历与目标JD的匹配度
python skill/scripts/match_analysis.py \
    --resume data/我的简历.txt \
    --jd data/目标岗位JD.txt
```

**输出内容：**
- 匹配度评分（加权计算：技术技能×2，软素质×0.5）
- 已匹配技能列表
- 缺失技能列表
- 语义级别的差距分析
- 优先级排序的改进建议

---

### 3. 经历 STAR 标准化改写

将大白话描述的工作/项目经历，改写成STAR法则的专业表达。

```bash
# 将大白话经历改写为STAR格式
python skill/scripts/star_rewrite.py \
    --input data/我的经历描述.txt
```

**输出内容：**
- STAR完整表述（80-150字，可直接放入简历）
- S/T/A/R各部分详解
- 改写说明（哪里做了优化）
- 可进一步量化的方向建议

---

### 4. 简历重构

综合诊断结果、匹配分析、STAR改写结果，生成一版完整的优化简历。

```bash
# 不带JD的通用优化
python skill/scripts/resume_rebuilder.py \
    --resume data/我的简历.txt

# 带JD的针对性优化（推荐）
python skill/scripts/resume_rebuilder.py \
    --resume data/我的简历.txt \
    --jd data/目标岗位JD.txt
```

**输出内容：**
- 完整优化版简历（可直接使用）
- 修改说明（列出了改了什么、为什么改）
- 自动保存为 data/optimized_resume.md

---

### 5. 导出

将优化后的简历导出为整洁的 Markdown 文件。

```bash
# 导出最近一次优化结果
python skill/scripts/exporter.py \
    --output 我的优化简历.md

# 从指定文件导出
python skill/scripts/exporter.py \
    --from-file data/last_optimized_resume.json \
    --output 指定版本.md
```

**输出内容：**
- 输出的 .md 文件（直接可用）

---

### 6. 投递建议

根据匹配分析结果，给出是否投递及改进方向的建议。

```bash
# 方式一：直接传入简历和JD
python skill/scripts/advice_generator.py \
    --resume data/我的简历.txt \
    --jd data/目标岗位JD.txt

# 方式二：基于匹配分析结果（推荐，更精准）
python skill/scripts/advice_generator.py \
    --match-file data/last_match_result.json
```

**输出内容：**
- 投递等级（强烈推荐/建议投递/优化后投递/不建议投递）
- 优势分析
- 短板分析
- 方案A：现在投（好处/风险/投前准备）
- 方案B：准备X天后投（具体要做的事）
- 简历优化重点
- 风险提示

---

## 完整闭环流程

推荐第一次使用时运行完整六步闭环（在统一入口菜单中选"完整六步闭环"）：

```
① 简历诊断 ──→ 诊断报告
② 匹配分析 ──→ 匹配报告
③ STAR改写 ──→ 优化表述（可选）
④ 简历重构 ──→ 完整优化版简历
⑤ 导出 ──→ 可用的 .md 文件
⑥ 投递建议 ──→ 两套方案对比
```

前一步的输出自动传给后一步，你只需输入一次简历和JD路径。

## 输入文件格式

### 简历格式建议
```
姓名：XXX
联系方式：XXX

教育背景
XXXX年XX月 - XXXX年XX月  XX大学  XX专业

技能
- 技能1
- 技能2

项目经历
项目名称（XXXX年XX月 - XXXX年XX月）
项目描述...

工作/实习经历
公司名称（XXXX年XX月 - XXXX年XX月）
工作描述...
```

### JD格式建议
```
岗位名称：XXX

岗位职责
- 职责1
- 职责2

任职要求
- 要求1
- 要求2
```

### 经历描述格式建议

大白话写就行，越具体越好，包括：
- 你在什么场景下做的
- 用了什么工具/方法
- 做了什么具体工作
- 取得了什么效果

## 注意事项

1. **文件编码**：所有输入文件请使用 UTF-8 编码
2. **API Key**：Key 只设置一次，重启终端后需要重新设置
3. **输出解读**：AI 的分析和建议仅供参考，最终判断由你来做
4. **多次运行**：同一份数据多次运行，结果可能略有差异（LLM 的随机性）
5. **流程顺序**：诊断和匹配分析是简历重构的前置步骤，建议先跑这两个再看效果
