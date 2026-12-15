# 每日链接 → 图文知识邮件（仓库收件箱版）

**你的工作**：白天把想整理的文章链接贴进仓库里的 **`inbox.md`**（每行一个，`#` 开头是可注释）。
**自动化**：每天 **09:30（北京时间）** GitHub Actions 自动读 `inbox.md` → 抓正文 + 保留原文图片 → AI 归纳 → 发到你的邮箱一份**图文 HTML 总结**（图片内嵌、全部链接附在末尾）→ 发送成功后自动清空 `inbox.md`、把链接归档到 `archive.md` 并提交，**不重复**。

## 文件
| 文件 | 作用 |
|---|---|
| `main.py` | 主程序：读 inbox → 抓取+归纳 → 图文邮件 → 归档清理 |
| `.github/workflows/link-email.yml` | 每天 09:30 定时（在仓库根目录） |
| `inbox.md` | 收件箱：你把链接贴这里 |
| `archive.md` | 已处理链接归档（自动） |

## 你需要提供的（配置一次，就这些）
1. **QQ 邮箱「授权码」**（只用于发信）
   QQ邮箱网页 → 设置 → 账号 → 「POP3/IMAP/SMTP/Exchange…服务」→ 开启 **SMTP** 并生成**授权码**（16位字符串）。→ 用作下面 `SMTP_PASS`。
2. **GitHub Secrets**（仓库 `Settings → Secrets → Actions` 添加）：
   - `SMTP_HOST` = `smtp.qq.com`
   - `SMTP_PORT` = `465`
   - `SMTP_USER` = `2044958276@qq.com`
   - `SMTP_PASS` = 你的 QQ 邮箱**授权码**
   - `EMAIL_TO` = 收总结的邮箱（填 `2044958276@qq.com` 或你想收的）
   - `DEEPSEEK_API_KEY` = 大模型 Key（用魔搭免费 API 则加 `MLLM_BASE_URL=https://api-inference.modelscope.cn/v1`、`MLLM_MODEL=deepseek-ai/DeepSeek-V3`）
3. **合并分支到 main**：定时只会跑在 main（默认分支）上。把含本链路的 PR 合并到 main 后，09:30 自动生效。（合并前可用 `workflow_dispatch` 手动跑一次测试。）

## 每天怎么用
打开仓库里的 `inbox.md` → 点「编辑」→ 把当天的链接一行一个粘进去 → 保存（提交）。第二天 09:30 邮箱自动收图文总结。
（另：也支持你在 Issue/评论里贴链接——如需要，我可以把读取入口再加一个。）

## 常见问题
- 微信文章图片偶尔 403：会保留文字归纳，图缺失不影响内容。
- 当天没贴链接：任务打印「无链接」并跳过，不会误发空邮件。
- 发送失败会保留 `inbox.md` 内容，次日重试，不丢链接。