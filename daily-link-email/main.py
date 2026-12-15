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
import ssl
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.header import Header
from email.utils import formataddr
from urllib.parse import urljoin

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
IMAGES_PER_ARTICLE = int(os.environ.get("IMAGES_PER_ARTICLE", "6"))
MAX_IMAGE_BYTES = int(os.environ.get("MAX_IMAGE_BYTES", "800000"))
TOTAL_IMAGE_CAP = int(os.environ.get("TOTAL_IMAGE_CAP", "40"))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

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

def archive_and_clear(processed):
    from datetime import datetime
    pset = set(processed)
    kept = [u for u in read_links_raw() if u not in pset]
    with open(INBOX, "w", encoding="utf-8") as f:
        f.write("# 收件箱：每行一个文章链接（# 开头为注释）\n")
        for u in kept:
            f.write(u + "\n")
    with open(ARCHIVE, "a", encoding="utf-8") as f:
        f.write(f"\n## {datetime.now().strftime('%Y-%m-%d')} 处理 {len(processed)} 篇\n")
        for u in processed:
            f.write(u + "\n")

def git_commit():
    try:
        import subprocess
        subprocess.run(["git", "config", "user.name", "Daily-Link-Compiler"], check=False, capture_output=True)
        subprocess.run(["git", "config", "user.email", "daily-link@users.noreply.github.com"], check=False, capture_output=True)
        subprocess.run(["git", "add", INBOX, ARCHIVE], check=False, capture_output=True)
        r = subprocess.run(["git", "commit", "-m", "[auto] daily link email: 清空收件箱并归档"], check=False, capture_output=True)
        if r.returncode == 0:
            subprocess.run(["git", "push"], check=False, capture_output=True)
            print("🗂 收件箱已清空并提交。")
        else:
            print("（本次无变更，无需提交）")
    except Exception as e:
        print(f"⚠️ 提交失败(不影响已发送): {e}")

# ── 抓取正文与图片 ──────────────────────────
def fetch_article(url):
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
    title = soup.find("title").get_text(strip=True) if soup.find("title") else url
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
            cid = f"img{len(images)}"
            images.append({"cid": cid, "data": ir.content, "mimetype": ctype,
                           "filename": f"{cid}.{ext}"})
            if len(images) >= IMAGES_PER_ARTICLE:
                break
        except Exception:
            continue
    return {"url": url, "title": title, "text": text, "images": images}

# ── LLM 归纳 ───────────────────────────────
def summarize(article):
    try:
        r = client.chat.completions.create(
            model=MLLM_MODEL,
            messages=[
                {"role": "system", "content": "你是资深行业分析师，把文章压缩成高质量学习笔记。"},
                {"role": "user", "content": f"标题：{article['title']}\n正文：{article['text']}\n\n"
                    "请按下面结构输出，仅输出该结构：\n"
                    "核心：一句话概括\n要点：\n- (3到5条，含具体数据/术语)\n值得学：一句可执行的思考点"},
            ],
            temperature=0.4,
        )
        return r.choices[0].message.content.strip()
    except Exception as e:
        print(f"⚠️ 归纳失败: {e}")
        return "核心：未能生成摘要\n要点：- （模型调用失败）"

# ── 邮件组装 ───────────────────────────────
def _esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def build_email(articles):
    from datetime import datetime
    now = datetime.now().strftime("%Y-%m-%d")
    html_parts = [f"""
<html><body style="font-family:'Segoe UI',Arial,'Microsoft YaHei',sans-serif;background:#f4f5f7;margin:0;padding:24px;">
<h2 style="color:#1E8E94;">📚 每日知识汇总 · {now}</h2>
<p style="color:#666;">本次整理 <b>{len(articles)}</b> 篇 · 原文图片保留 · 全文链接在末尾</p>
<hr style="border:none;border-top:1px solid #ddd;">"""]
    appendix, gi = [], 0
    for n, a in enumerate(articles, 1):
        html_parts.append(f"""
<div style="background:#fff;border-radius:12px;padding:18px 20px;margin:14px 0;box-shadow:0 1px 4px rgba(0,0,0,.08);">
<h3 style="margin:0 0 8px;color:#111;">{n}. {_esc(a['title'])}</h3>""")
        for im in a["images"]:
            gi += 1
            if gi > TOTAL_IMAGE_CAP:
                break
            html_parts.append(f'<img src="cid:{im["cid"]}" style="max-width:100%;border-radius:6px;margin:6px 0;"/>')
        html_parts.append(f'<div style="color:#333;line-height:1.6;font-size:14px;">{_esc(a["text"])}</div>'
                          f'<p style="margin-top:10px;"><a href="{a["url"]}" style="color:#1E8E94;">🔗 阅读原文链接</a></p></div>')
        appendix.append(f'<li><a href="{a["url"]}">{_esc(a["title"])}</a></li>')
    html_parts.append(f"""
<h3 style="color:#1E8E94;">🔗 本期全部原文链接</h3>
<ol>{''.join(appendix)}</ol>
<p style="color:#999;font-size:12px;">由 GitHub Actions 定时生成 · AI 归纳 · 图片保留自原文</p>
</body></html>""")
    subject = f"【{EMAIL_SUBJECT}】{now}（{len(articles)} 篇）"
    return subject, "".join(html_parts)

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
    for u in links:
        a = fetch_article(u)
        if not a["text"] and not a["images"]:
            print(f"⛔ 抓取失败跳过: {u}")
            continue
        a["text"] = summarize(a)
        articles.append(a)
        processed.append(u)
        print(f"✅ {a['title'][:40]}（图 {len(a['images'])}）")

    if not articles:
        print("⚠️ 无可整理文章，不发送。")
        return

    subject, body = build_email(articles)
    try:
        send(subject, body, articles)
    except Exception as e:
        print(f"❌ 发送失败，收件箱未清理（链接保留明早重试）：{e}")
        sys.exit(1)

    archive_and_clear(processed)   # 清 inbox、追加 archive
    git_commit()                   # 提交，让下一次不重复

if __name__ == "__main__":
    main()