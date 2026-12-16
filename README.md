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

# 日常提交
git add -A
git commit -m "说明这次改了什么"
git push
```

## GitHub 连接方式（重要）

这个网络环境下 `https://github.com` 的 443 端口连不上（TCP 超时 / Connection reset），**不要用 HTTPS 地址，用 SSH**。

- 远程地址：`git@github.com:CRIS0726/ai-career.git`
- 密钥：`C:\Users\51906\.ssh\id_ed25519`（私钥，绝不外传）和 `id_ed25519.pub`（公钥，已添加到 GitHub 账号 Settings → SSH keys）
- SSH 配置：`C:\Users\51906\.ssh\config`，主入口走标准 22 端口
- 验证命令：`ssh -T git@github.com`，看到 `Hi CRIS0726! You've successfully authenticated` 即正常

### 22 端口被封时的备胎（走 443）

`~/.ssh/config` 里已预置备用 Host `github.com-443`（指向 `ssh.github.com:443`），切换只改远程地址：

```powershell
git remote set-url origin git@github.com-443:CRIS0726/ai-career.git
git push
```

想切回 22 端口：

```powershell
git remote set-url origin git@github.com:CRIS0726/ai-career.git
```

### 换机器 / 重装系统后怎么恢复

1. 新机器上 `ssh-keygen -t ed25519 -C "51906@github"`（或把旧的 `id_ed25519` 和 `config` 拷到 `%USERPROFILE%\.ssh\`）
2. 把新公钥贴到 https://github.com/settings/keys
3. `git clone git@github.com:CRIS0726/ai-career.git D:\ai-career`
4. 用 Python 3.12 重建虚拟环境：`python -m venv D:\ai-career\venv`

### 常见报错对照

| 报错 | 原因 | 解决 |
| --- | --- | --- |
| `Failed to connect to github.com port 443 after 211000 ms` | HTTPS 地址在这个网络被卡 | 改用 SSH 地址，见上 |
| `Permission denied (publickey)` | 公钥没加到 GitHub，或密钥路径不对 | 检查 `ssh -T git@github.com`，确认 `~/.ssh/config` 的 `IdentityFile` 指向 `id_ed25519` |
| `Connection reset by 20.xxx` / `Could not resolve hostname` | DNS 被污染或 22 端口被封 | 切到 `github.com-443` 备胎 |
| `Host key verification failed` | `known_hosts` 里旧记录不匹配 | 删掉 `C:\Users\51906\.ssh\known_hosts` 里对应 github.com 那行，重连输 `yes` |

## 进度

- [ ] P0（第 1 周）：环境跑通 / GitHub 有仓库 / 30 条 JD 频次表
