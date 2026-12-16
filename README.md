# ai-career — AI 转行学习仓库

这是我执行「26 周 AI 转行学习方案」的全过程仓库，记录每一周的练习、脚本和产出。
目标岗位方向：AI 应用开发 / 大模型（LLM）开发。

**仓库根目录：`D:\ai-career`。以后所有学习资料、代码、笔记都放这里，不要放 C 盘。**

## 目录用途

| 目录 | 用途 |
| --- | --- |
| `data/` | 原始数据与调研结果。`jd_data.csv` 是 JD 收集表（本人填写），`jd_keyword_report.csv` 是脚本统计出的频次报告 |
| `scripts/` | 学习过程中写的小工具脚本，目前有 JD 关键词统计脚本 |
| `notes/` | 每周笔记、踩坑记录、面试复盘 |
| `tools/` | 绿色版工具（目前是 PortableGit），不进 Git |
| `venv/` | Python 虚拟环境，仅本地存在，不进 Git |

## 环境

- Python 3.12：装在 `C:\Users\51906\AppData\Local\Programs\Python\Python312`（解释器本体留在 C 盘，不要随意搬）
- Git 2.56：绿色版在 `D:\ai-career\tools\PortableGit`
- 虚拟环境：`D:\ai-career\venv`

激活虚拟环境：

```powershell
cd D:\ai-career
.\venv\Scripts\Activate.ps1
```

## 常用命令

```powershell
# 统计 JD 关键词频次（默认读 data/jd_data.csv）
python scripts\jd_keywords.py

# 看前 15 个高频词
python scripts\jd_keywords.py --top 15
```

## 进度

- [ ] P0（第 1 周）：环境跑通 / GitHub 有仓库 / 30 条 JD 频次表
