# 每日链接 → 图文知识邮件（邮箱收件箱版）

**你的工作**：白天把想整理的文章链接发一封邮件到你的 QQ 邮箱（如 `2044958276@qq.com`，主题随便，正文放链接，一行一个）。
**自动化**：每天 **09:30（北京时间）** GitHub Actions 自动登录这个邮箱取未读 → 抓正文 + 保留原文图片 → AI 归纳 → 发到你邮箱一份**图文 HTML 总结**（图片内嵌、全部链接附在末尾）→ 处理过的邮件自动标记已读，不重复。

## 文件
| 文件 | 作用 |
|---|---|
| `main.py` | 主程序：IMAP 读收件箱 → 抓取+归纳 → 图文邮件 → 标记已读 |
| `.github/workflows/daily-link-summary.yml` | 每天 09:30 定时任务 |
| `inbox.md` | 备用收件箱（可选，每行一个链接；主通道是邮箱） |

## 你需要提供的（配置一次）
1. **在 QQ 邮箱开启 IMAP/SMTP 并生成「授权码」**
   QQ邮箱网页 → 设置 → 账号 → 「POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务」→ 开启 **IMAP/SMTP** → 生成一个**授权码**（一串16位字母）。
   ⚠️ 授权码 ≠ QQ密码；这个授权码就是我代码里用的 `IMAP_PASS` / `SMTP_PASS`。
2. **在 GitHub 建一个仓库**，把本目录文件推上去。
3. **GitHub → Settings → Secrets → Actions** 添加（点击 New repository secret 逐个加）：
   - `IMAP_HOST` = `imap.qq.com`
   - `IMAP_PORT` = `993`
   - `IMAP_USER` = `2044958276@qq.com`
   - `IMAP_PASS` = 你刚生成的**授权码**
   - `SMTP_HOST` = `smtp.qq.com`
   - `SMTP_PORT` = `465`
   - `SMTP_USER` = `2044958276@qq.com`
   - `SMTP_PASS` = 同一个**授权码**
   - `EMAIL_TO` = 收总结的邮箱（常用 `2044958276@qq.com`，想发别的邮箱就填别的）
   - `DEEPSEEK_API_KEY` = 大模型 Key（用魔搭免费 API 则加 `MLLM_BASE_URL=https://api-inference.modelscope.cn/v1` 和 `MLLM_MODEL=deepseek-ai/DeepSeek-V3`）
4. 首次手动验证：仓库 `Actions` → 若禁用先 Enable → 点 **Run workflow** 手动跑一次。
   跑之前给 `2044958276@qq.com` 发一封带 1~2 条链接的测试邮件，确认总结能发到你的邮箱。

之后每天 09:30 自动运行，你只需要**随手给邮箱发带链接的邮件**即可。

## 常见问题
- 收件箱邮箱和发件邮箱用同一个（授权码通用）；想分开也支持，各自设 Secret。
- 微信文章图片偶尔 403 抓不到：会保留文字归纳，图缺失会在邮件里没有（不影响内容）。
- 某天没发链接：任务会打印「无新链接」并跳过，不会误发空邮件。