#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Daily Link → Knowledge Email（仓库收件箱版）

用法：把想整理的文章链接贴进仓库里的 inbox.md（每行一个）——
     每天 09:30（北京时间）由 GitHub Actions 定时调用：
 1. 读 inbox.md 里的链接（去重）
 2. 逐篇抓原文正文 + 下载原文相关图片
 3. LLM 归纳成「核心 + 要点 + 值得学」
 4. 生成图文 HTML 邮件（图片内嵌 CID）发到你的邮箱
 5. 发送成功后清空 inbox.md、把处理过的链接追加到 archive.md，并 git commit
    （用内置 GITHUB_TOKEN，需 workflow 里 contents: write）

依赖：requests beautifulsoup4 lxml openai  （workflow 已装）
"""
import os
import re
import sys
import time
import ssl
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.header import Header
from email.utils import formataddr
from urllib.parse import urljoin
import base64

import requests
from bs4 import BeautifulSoup
from openai import OpenAI

# ── 大模型 ─────────────────────────────────
API_KEY = os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("MODEL_API_KEY")
MLLM_BASE_URL = os.environ.get("MLLM_BASE_URL", "https://api.deepseek.com")
MLLM_MODEL = os.environ.get("MLLM_MODEL", "deepseek-chat")
client = OpenAI(api_key=API_KEY, base_url=MLLM_BASE_URL)

# ── 邮件（只用来发信）──────────────────────
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.qq.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "465"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")           # QQ邮箱「授权码」
EMAIL_FROM = os.environ.get("EMAIL_FROM", SMTP_USER)
EMAIL_TO = [e.strip() for e in os.environ.get("EMAIL_TO", "").split(",") if e.strip()]
EMAIL_SUBJECT = os.environ.get("EMAIL_SUBJECT", "每日知识汇总")

# ── 收件箱（仓库里的文件）───────────────────
INBOX = os.environ.get("INBOX", "inbox.md")
ARCHIVE = os.environ.get("ARCHIVE", "archive.md")

# ── 图片与数量 ──────────────────────────────
IMAGES_PER_ARTICLE = int(os.environ.get("IMAGES_PER_ARTICLE", "4"))  # 每篇上限（防堆砌）
MAX_IMAGE_BYTES = int(os.environ.get("MAX_IMAGE_BYTES", "800000"))
TOTAL_IMAGE_CAP = int(os.environ.get("TOTAL_IMAGE_CAP", "28"))       # 整封上限
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

# ── GitHub 写回（用 Contents API，替代脆弱的子进程 git push）──
GH_REPO = os.environ.get("GITHUB_REPOSITORY", "haitao-yue/AI-Info-Distiller")
GH_TOKEN = os.environ.get("GH_WRITE_TOKEN", "") or os.environ.get("GITHUB_TOKEN", "")
GH_BRANCH = os.environ.get("GH_BRANCH", "main")
GH_REL = os.environ.get("GH_SUBDIR", "daily-link-email")   # 仓库内子目录，空为根


def gh_request(method, api_path, payload=None):
    url = f"https://api.github.com{api_path}"
    headers = {"Authorization": f"Bearer {GH_TOKEN}",
               "Accept": "application/vnd.github+json"}
    r = requests.request(method, url, json=payload, headers=headers, timeout=30)
    return r


def gh_read_file(rel_path):
    """读取仓库内某文件内容；不存在返回 None。rel_path 相对 GH_REL 目录。"""
    full = f"{GH_REL}/{rel_path}" if GH_REL else rel_path
    r = gh_request("GET", f"/repos/{GH_REPO}/contents/{full}?ref={GH_BRANCH}")
    if r.status_code != 200:
        return None
    return r.json()


def gh_write_file(rel_path, new_content, commit_msg):
    """PUT 覆盖仓库内某文件（读当前 sha 再写，保证更新而非新建）。"""
    full = f"{GH_REL}/{rel_path}" if GH_REL else rel_path
    cur = gh_read_file(rel_path)
    payload = {"message": commit_msg, "branch": GH_BRANCH,
               "content": base64.b64encode(new_content.encode("utf-8")).decode()}
    if cur and cur.get("sha"):
        payload["sha"] = cur["sha"]
    r = gh_request("PUT", f"/repos/{GH_REPO}/contents/{full}", payload)
    if r.status_code in (200, 201):
        return True
    print(f"  ⚠️ 库内文件写回失败 {rel_path}: {r.status_code} {r.text[:160]}")
    return False

# ── 收件箱读取 ───────────────────────────────
def read_links_raw():
    out = []
    if os.path.exists(INBOX):
        for ln in open(INBOX, encoding="utf-8"):
            ln = ln.strip()
            if ln.startswith("http://") or ln.startswith("https://"):
                out.append(ln)
    return out

def read_links():
    seen, out = set(), []
    for u in read_links_raw():
        if u not in seen:
            seen.add(u); out.append(u)
    return out

def archive_and_clear(processed, articles=None, kb_file="knowledge-base.md"):
    """用 GitHub Contents API：
      - 把已处理链接追加进 archive（去重）
      - 把每篇完整结构化笔记累积进 knowledge-base.md（长期知识库，去重）
      - 清空 inbox
    不再依赖子进程 git push，保证真的落库 → 不会重复发信。"""
    pset = set(processed)
    kept = [u for u in read_links_raw() if u not in pset]
    new_inbox = "# 收件箱：每行一个文章链接（# 开头为注释）\n" + "\n".join(kept) + ("\n" if kept else "")

    with open(INBOX, "w", encoding="utf-8") as f:
        f.write(new_inbox)   # 先写本地，方便调试

    # 读远端 archive，去重后追加
    arch_remote = gh_read_file(ARCHIVE)
    if arch_remote and arch_remote.get("content"):
        arch = base64.b64decode(arch_remote["content"]).decode("utf-8", "replace")
    else:
        arch = ""
    already = {ln.strip() for ln in arch.splitlines() if ln.strip().startswith(("http://", "https://"))}
    new_links = [u for u in processed if u not in already]
    if new_links:
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        arch += f"\n## {today} 处理 {len(new_links)} 篇\n" + "\n".join(new_links) + "\n"
    with open(ARCHIVE, "w", encoding="utf-8") as f:
        f.write(arch)

    # ── 长期知识库：knowledge-base.md（累积全部文章，去重）──
    kb_updated = False
    if articles:
        kb = _load_kb(kb_file)
        kb_links = _kb_links(kb)
        new_docs = [a for a in articles if a["url"] not in kb_links]
        app = []
        for a in new_docs:
            app.append(_render_kb_entry(a))
        if app:
            kb = kb.rstrip() + "\n\n" + "\n".join(app) + "\n"
            with open(kb_file, "w", encoding="utf-8") as f:
                f.write(kb)
            kb_updated = True

    ok_a = gh_write_file(ARCHIVE, arch, "[auto] 归档已处理链接（去重）")
    ok_i = gh_write_file(INBOX, new_inbox, "[auto] 清空收件箱（今日已发送）")
    ok_kb = True
    if kb_updated:
        ok_kb = gh_write_file(kb_file, kb, "[auto] 知识库新增文章（去重累积）")
    if ok_a and ok_i and ok_kb:
        print("🗂 已用 GitHub API 归档、更新知识库并清空收件箱（保证不重复）。")
    else:
        print("⚠️ 远端写回未完全成功——请人工检查，但不影响已发送的邮件。")


def _load_kb(kb_file):
    r = gh_read_file(kb_file)
    if r and r.get("content"):
        return base64.b64decode(r["content"]).decode("utf-8", "replace")
    header = ("# 📚 文章知识库（长期累积）\n\n"
              "> 所有处理过的文章完整笔记都沉淀在这里，按日期累积，可检索、可给 AI 当记忆。\n"
              "> 每天 09:30 处理后自动追加；同链接只会记一次，绝不重复。\n\n")
    return header


def _kb_links(kb):
    out = set()
    for ln in kb.splitlines():
        ln = ln.strip()
        m = re.search(r"\((https?://[^)]+)\)", ln)
        if m:
            out.add(m.group(1))
            continue
        if ln.startswith("- 🔗 "):
            url = ln[4:].strip()
            # 去掉可能的 md 链接末端
            url = url.split(" ")[0].rstrip(")")
            if url.startswith(("http://", "https://")):
                out.add(url)
    return out


def _render_kb_entry(a):
    from datetime import datetime
    s = a.get("summary") or {}
    date = datetime.now().strftime("%Y-%m-%d")
    lines = [f"### {a['title']}",
             f"- 📅 {date}",
             f"- 🔗 {a['url']}"]
    if s.get("core"):
        lines.append(f"- 💡 **核心**：{s['core']}")
    if s.get("points"):
        lines.append("- ▍**要点**：")
        for p in s["points"]:
            lines.append(f"  - {p}")
    if s.get("learn"):
        lines.append(f"- ✅ **值得学**：{s['learn']}")
    if s.get("detail"):
        lines.append(f"- 📖 **深入解读**：{s['detail']}")
    if a.get("images"):
        lines.append("- 🖼 **文中图片**（原文）：")
        for im in a["images"]:
            if im.get("src"):
                lines.append(f"  - {im['src']}")
    lines.append("")
    return "\n".join(lines)


def git_commit():
    """已由 archive_and_clear 的 Contents API 写回取代（保留占位，不执行），
    避免子进程 git push 在 Actions 里静默失败导致重复发信。"""
    pass

# ── 抓取正文与图片 ──────────────────────────
def fetch_article(url, art_idx=0):
    try:
        r = requests.get(url, headers={"User-Agent": UA, "Referer": url}, timeout=25)
        r.raise_for_status()
        html = r.text
    except Exception:
        try:
            rr = requests.get(f"https://r.jina.ai/{url}", headers={"User-Agent": UA}, timeout=25)
            return {"url": url, "title": url, "text": rr.text[:4000], "images": []}
        except Exception:
            return {"url": url, "title": url, "text": "", "images": []}

    soup = BeautifulSoup(html, "lxml")
    t = soup.find("title")
    title = t.get_text(strip=True) if t else ""
    if not title:
        og = soup.find("meta", property="og:title") or soup.find("meta", attrs={"name": "og:title"})
        title = (og.get("content") or "").strip() if og else ""
    if not title:
        title = url
    body = soup.find(attrs={"id": "js_content"}) or soup.body or soup
    for tag in body(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()
    text = re.sub(r"\s+", " ", body.get_text(" ", strip=True))[:7000]

    images = []
    for img in body.find_all("img"):
        src = img.get("data-src") or img.get("src") or ""
        if not src or src.startswith("data:"):
            continue
        if src.startswith("//"):
            src = "https:" + src
        src = urljoin(url, src)
        if any(x in src for x in ("emoji", "blank.gif", "loader")):
            continue
        try:
            ir = requests.get(src, headers={"User-Agent": UA, "Referer": url}, timeout=20)
            if ir.status_code != 200 or len(ir.content) < 2000 or len(ir.content) > MAX_IMAGE_BYTES:
                continue
            ctype = (ir.headers.get("content-type") or "").split(";")[0].strip()
            if ctype not in ("image/jpeg", "image/png", "image/gif", "image/webp"):
                ctype = "image/jpeg"
            ext = {"image/jpeg": "jpg", "image/png": "png",
                   "image/gif": "gif", "image/webp": "webp"}[ctype]
            # 关键修复：CID 全局唯一（文章索引+图索引），否则同一封里多篇文章
            # 的 img0/img1 重复，客户端会把所有图都串到第一篇（超节点）上
            cid = f"a{art_idx}i{len(images)}"
            images.append({"cid": cid, "data": ir.content, "mimetype": ctype,
                           "filename": f"{cid}.{ext}", "src": src})
            if len(images) >= IMAGES_PER_ARTICLE:
                break
        except Exception:
            continue
    return {"url": url, "title": title, "text": text, "images": images}

# ── LLM 归纳 ───────────────────────────────
def summarize(article):
    import json
    import time
    system = ("你是资深行业分析师与科普作者，擅长把长文浓缩成『一眼看懂、又能深入学懂』的中文学习笔记。"
                  "回答必须严格是一个合法 JSON 对象，不要包裹 markdown 代码块，不要输出 JSON 之外的任何文字。格式："
                  "{\"core\":\"一句话讲清全文核心结论(≤25字)\","
                  "\"points\":[\"1. 有价值的完整要点：用一/两小句讲清机制、数据或结论\",\"2. ...\",\"3. ...\"],"
                  "\"learn\":\"一句可执行的思考或观点(≤40字)\","
                  "\"detail\":\"一段150-250字通俗讲解：用大白话讲清本篇的来龙去脉和为什么重要，先讲关系和画面再给结论\"}"
                  "【重点突出】在 core、points、learn、detail 的所有文本里，把最关键的实词用 **双星号加粗** 标出来——"
                  "包括关键结论、专业术语、具体数字与单位(如 **3.2Tbps**、**NCCL**、**PAM4**、**环拓扑**)。"
                  "每句话里加粗 1-3 处最该被一眼看到的东西，不要整句全加粗，也不要因加粗而遗漏内容。")
    user = (f"文章标题：{article['title']}\n\n正文：{article['text']}\n\n请只输出上述 JSON。要点给我4-6条，每一条都要具体、有信息量，"
            f"让人读完要点能大致掌握全文。记得把关键数字、术语、结论用 **加粗** 标出。")
    last_txt = ""
    for attempt in range(3):
        u = user
        if attempt > 0:
            u = user + "\n（注意：上一次输出不是合法 JSON。这次必须严格只输出一个 JSON 对象，以{开头以}结尾，不要任何解释、代码块、或其它文字。）"
        try:
            r = client.chat.completions.create(
                model=MLLM_MODEL,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": u}],
                temperature=0.4,
            )
            txt = r.choices[0].message.content.strip()
        except Exception as e:
            msg = str(e)
            if ("429" in msg or "rate" in msg.lower() or "Too many" in msg) and attempt < 3:
                print(f"⏳ 遇限流(429)，{attempt+1}秒后重试…")
                time.sleep(attempt + 1)
                continue
            print(f"⚠️ 归纳失败: {e}")
            return {"core": "未能生成摘要", "points": [], "learn": "", "detail": ""}
        last_txt = txt
        data = {}
        m = re.search(r"\{.*\}", txt, re.S)
        if m:
            try:
                data = json.loads(m.group(0))
            except Exception:
                data = {}
            if not isinstance(data, dict):
                data = {}
        core = str(data.get("core") or "").strip()
        points = [str(x).strip() for x in (data.get("points") or []) if str(x).strip()]
        learn = str(data.get("learn") or "").strip()
        detail = str(data.get("detail") or "").strip()
        if core or points or learn or detail:
            return {"core": core, "points": points, "learn": learn, "detail": detail}
        if not txt.strip():
            return {"core": "未能生成摘要", "points": [], "learn": "", "detail": ""}
        print(f"↻ 模型未按JSON返回，第{attempt+2}次重试…")
    return {"core": "", "points": [], "learn": "", "detail": last_txt[:600]}

# ── 邮件组装 ───────────────────────────────
def _esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _rich(s):
    """转义 HTML 后，把 LLM 返回的 **关键实词** 渲染成高亮加粗（变色 + 加重）。"""
    if not s:
        return ""
    return re.sub(r"\*\*(.+?)\*\*", r'<strong class="hl">\1</strong>', _esc(s))

def build_email(articles):
    from datetime import datetime
    now = datetime.now().strftime("%Y-%m-%d")
    css = ("<style>"
      "body{font-family:'Segoe UI',Arial,'Microsoft YaHei',sans-serif;background:#eef1f4;margin:0;padding:20px;} "
      ".wrap{max-width:700px;margin:0 auto;} "
      "h2{color:#0f766e;margin:8px 0 2px;font-size:22px;} "
      ".sub{color:#64748b;font-size:13px;margin:4px 0 16px;} "
      ".card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:18px 20px;margin:0 0 16px;} "
      ".rtitle{font-size:16px;font-weight:700;color:#0f172a;margin:0 0 8px;line-height:1.4;} "
      ".badge{display:inline-block;background:#0f766e;color:#fff;border-radius:8px;padding:1px 9px;margin-right:7px;font-size:13px;} "
      ".core{background:#ecfdf5;border-left:4px solid #0f766e;padding:10px 12px;color:#115e59;font-weight:600;font-size:14px;margin:10px 0;border-radius:6px;} "
      "ul.pts{list-style:none;margin:10px 0 6px;padding:0;} "
      "ul.pts li{position:relative;padding:5px 0 5px 22px;color:#334155;font-size:14px;line-height:1.6;} "
      "ul.pts li:before{content:'▸';position:absolute;left:5px;color:#0f766e;font-weight:700;} "
      ".hl{color:#b45309;background:#fef3c7;font-weight:700;padding:0 2px;border-radius:3px;} "
      ".core .hl{color:#0f766e;background:#ccfbf1;} "
      ".learn .hl{color:#92400e;background:#fde68a;} "
      ".det p .hl{color:#b45309;background:#fef3c7;font-weight:700;} "
      ".learn{background:#fffbeb;border-left:4px solid #f59e0b;padding:8px 12px;color:#92400e;font-size:13px;margin:10px 0;border-radius:6px;} "
      ".det h4{margin:12px 0 4px;color:#0f766e;font-size:13px;} "
      ".det p{color:#333;font-size:14px;line-height:1.75;margin:4px 0 0;} "
      ".img{max-width:100%;border-radius:8px;margin:10px 0 2px;} "
      "a.link{display:inline-block;background:#0f766e;color:#fff !important;text-decoration:none;border-radius:8px;padding:7px 14px;font-size:13px;} "
      ".app h3{color:#0f766e;margin:16px 0 6px;} "
      ".app ol{color:#0f172a;font-size:14px;line-height:1.8;padding-left:20px;} "
      ".app a{color:#0f766e;} "
      ".foot{color:#94a3b8;font-size:12px;margin-top:14px;}"
      "</style>")
    parts = [f"""<html><head>{css}</head><body><div class="wrap">
<h2>📚 每日知识汇总 · {now}</h2>
<p class="sub">本次 {len(articles)} 篇 · AI 归纳 · 图片保留自原文 · 全文链接在文末</p>"""]
    appendix, gi = [], 0
    for n, a in enumerate(articles, 1):
        s = a.get("summary") or {}
        parts.append(f"""<div class="card">
<div class="rtitle"><span class="badge">{n}</span>{_esc(a['title'])}</div>""")
        if s.get("core"):
            parts.append(f'<div class="core">💡 {_rich(s["core"])}</div>')
        if s.get("points"):
            pts = "".join(f"<li>{_rich(p)}</li>" for p in s["points"])
            parts.append(f'<ul class="pts">{pts}</ul>')
        if s.get("learn"):
            parts.append(f'<div class="learn">✅ 值得学：{_rich(s["learn"])}</div>')
        if s.get("detail"):
            parts.append(f'<div class="det"><h4>📖 详细解读</h4><p>{_rich(s["detail"])}</p></div>')
        for im in a["images"]:
            gi += 1
            if gi > TOTAL_IMAGE_CAP:
                break
            parts.append(f'<img class="img" src="cid:{im["cid"]}"/>')
        parts.append(f'<p style="margin-top:10px;"><a class="link" href="{a["url"]}">🔗 阅读原文</a></p></div>')
        appendix.append(f'<li><a href="{a["url"]}">{_esc(a["title"])}</a></li>')
    parts.append(f"""<div class="app"><h3>🔗 本期全部原文链接</h3><ol>{''.join(appendix)}</ol></div>
<p class="foot">由 GitHub Actions 每日 09:30 定时生成 · AI 归纳 · 图片保留自原文</p></div></body></html>""")
    subject = f"【{EMAIL_SUBJECT}】{now}（{len(articles)} 篇）"
    return subject, "".join(parts)

# ── 发送 ───────────────────────────────────
def send(subject, body_html, articles):
    msg = MIMEMultipart("related")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = formataddr((str(Header("AI 知识汇总", "utf-8")), EMAIL_FROM))
    msg["To"] = ", ".join(EMAIL_TO)
    msg.attach(MIMEText(body_html, "html", "utf-8"))
    n = 0
    for a in articles:
        for im in a["images"]:
            part = MIMEImage(im["data"], _subtype=im["mimetype"].split("/")[-1])
            part.add_header("Content-ID", f"<{im['cid']}>")
            part["Content-Disposition"] = "inline"
            msg.attach(part); n += 1
    print(f"📎 内嵌图片 {n} 张")
    if SMTP_PORT == 465:
        srv = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=30)
    else:
        srv = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=30)
        srv.starttls(context=ssl.create_default_context())
    srv.login(SMTP_USER, SMTP_PASS)
    srv.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())
    srv.quit()
    print(f"✅ 邮件已发送：{subject}")

# ── 主流程 ─────────────────────────────────
def main():
    links = read_links()
    if not links:
        print("📭 仓库收件箱 inbox.md 无链接，今日不发送。")
        return
    print(f"📥 待处理链接 {len(links)} 条")

    articles, processed = [], []
    for idx, u in enumerate(links):
        a = fetch_article(u, art_idx=idx)
        if not a["text"] and not a["images"]:
            print(f"⛔ 抓取失败跳过: {u}")
            continue
        a["summary"] = summarize(a)
        articles.append(a)
        processed.append(u)
        sm = a["summary"]
        print(f"✅ {a['title'][:40]}（图 {len(a['images'])}）｜核心:{sm['core'][:30]} 要点{len(sm['points'])}条 解读{len(sm['detail'])}字")
        time.sleep(1.2)   # 批量多篇时降温，避免魔搭 429

    if not articles:
        print("⚠️ 无可整理文章，不发送。")
        return

    subject, body = build_email(articles)
    try:
        send(subject, body, articles)
    except Exception as e:
        print(f"❌ 发送失败，收件箱未清理（链接保留明早重试）：{e}")
        sys.exit(1)

    archive_and_clear(processed, articles)   # 清 inbox、追加 archive、累积知识库

if __name__ == "__main__":
    main()