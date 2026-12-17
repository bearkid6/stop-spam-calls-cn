#!/usr/bin/env python3
"""Build the static handbook in docs/ from data/*.json and site assets."""

from __future__ import annotations

import argparse
import filecmp
import html
import json
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SITE = ROOT / "site"
DOCS = ROOT / "docs"
BASE = "https://bearkid6.github.io/stop-spam-calls-cn"

NAV = [
    ("index.html", "首页"),
    ("playbooks.html", "按来源处理"),
    ("channels.html", "官方渠道"),
    ("generator.html", "文书生成"),
    ("laws.html", "法条"),
    ("limitations.html", "局限性"),
    ("sources.html", "来源与核对"),
]

CHECKED = "2026-12-17"


def load(name: str) -> dict:
    with (DATA / name).open(encoding="utf-8") as handle:
        return json.load(handle)


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def source_map(sources: dict) -> dict:
    return {item["id"]: item for item in sources["items"]}


def linkify(sources: dict, ids: list[str]) -> str:
    if not ids:
        return ""
    parts = []
    for sid in ids:
        item = source_map(sources)[sid]
        parts.append(
            f'<a href="{esc(item["url"])}" rel="noopener noreferrer">{esc(item["title"])}</a>'
        )
    return '<p class="meta">依据：' + "；".join(parts) + "</p>"


def phone_links(phones: list[dict]) -> str:
    if not phones:
        return ""
    bits = []
    for phone in phones:
        number = phone["number"]
        href = "tel:" + number.replace(" ", "").replace("转", "")
        bits.append(
            f'<a href="{esc(href)}">{esc(number)}</a>（{esc(phone["use"])}）'
        )
    return "<p>电话：" + "；".join(bits) + "</p>"


def validate(bundle: dict) -> None:
    sources = source_map(bundle["sources"])
    if bundle["sources"]["checked_on"] != CHECKED:
        raise SystemExit("sources.json checked_on 不是核对日")
    for item in bundle["sources"]["items"]:
        if not item["url"].startswith(("http://", "https://")):
            raise SystemExit(f"来源网址不正确：{item['id']}")
        if item["checked_on"] != CHECKED:
            raise SystemExit(f"来源核对日不一致：{item['id']}")
    for article in bundle["laws"]["articles"]:
        if "……" in article["text"] or "..." in article["text"]:
            raise SystemExit(f"法条疑似被省略：{article['id']}")
    for template in bundle["templates"]["templates"]:
        blob = "\n".join(template["blocks"])
        if "法律意见" not in blob:
            raise SystemExit(f"模板缺少法律意见声明：{template['id']}")
        if "回复TD" in blob or "回复 TD" in blob:
            raise SystemExit("模板不应指定未核实的退订代码")
    referenced = []
    for group in bundle["channels"]["groups"]:
        for item in group["items"]:
            referenced.extend(item["source_ids"])
    for book in bundle["playbooks"]["items"]:
        for step in book["steps"]:
            referenced.extend(step["source_ids"])
    for step in bundle["playbooks"]["common_steps"]:
        referenced.extend(step["source_ids"])
    for template in bundle["templates"]["templates"]:
        for law_id in template["law_ids"]:
            if law_id not in {article["id"] for article in bundle["laws"]["articles"]}:
                raise SystemExit(f"模板引用了不存在的法条：{law_id}")
    missing = sorted({sid for sid in referenced if sid not in sources})
    if missing:
        raise SystemExit("引用了不存在的来源：" + ", ".join(missing))
    banned = ("回复TD", "付费删", "保证停止", "包删")
    raw = json.dumps(bundle, ensure_ascii=False)
    for word in banned:
        if word in raw and word != "保证停止":
            # “不能保证停止”是应当出现的限度说明。
            if word == "保证停止":
                continue
        if word in ("回复TD", "付费删", "包删") and word in raw:
            raise SystemExit(f"数据里出现了不该出现的说法：{word}")


def layout(title: str, body: str, current: str) -> str:
    nav = []
    for href, label in NAV:
        current_attr = ' aria-current="page"' if href == current else ""
        nav.append(f'<a href="{href}"{current_attr}>{esc(label)}</a>')
    description = "骚扰电话与个人信息减害手册。按来源处理、核对官方渠道，并在浏览器里生成删除、停营销和投诉草稿。不是法律意见。"
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(description)}">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'">
<title>{esc(title)} · 骚扰电话与个人信息减害手册</title>
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<a class="skip" href="#content">跳到正文</a>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="index.html">
      <svg class="mark" viewBox="0 0 32 32" aria-hidden="true">
        <rect width="32" height="32" rx="7" fill="#c47a3a"></rect>
        <rect x="8" y="6" width="16" height="20" rx="2" fill="none" stroke="#143528" stroke-width="2"></rect>
        <path d="M11 12h10M11 16h10M11 20h6" stroke="#143528" stroke-width="1.8" stroke-linecap="round"></path>
      </svg>
      <span>
        <span class="name">骚扰电话与个人信息减害手册</span>
        <p class="kicker">民间整理 · 不是政府网站 · 不是法律意见</p>
      </span>
    </a>
    <nav class="nav" aria-label="本站">
      {''.join(nav)}
    </nav>
  </div>
</header>
<div class="alert-bar">
  <div class="wrap">
    <p>像诈骗：先打 <a href="tel:110">110</a>。拿不准：打 <a href="tel:96110">96110</a>。本站只在你的浏览器里生成草稿，不会替你发送，也不收集填写内容。核对日期 {CHECKED[:7]}（{CHECKED}）。</p>
  </div>
</div>
<main id="content" class="wrap">
<h1>{esc(title)}</h1>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p>代码采用 MIT 许可证。手册说明、操作清单和文书模板采用 CC BY 4.0。法律法规原文以官方文本为准。</p>
    <p>数据文件在仓库的 <code>data/</code> 目录。页面由 <code>python3 scripts/build.py</code> 生成，请不要只改 <code>docs/</code> 里的正文。</p>
    <p><a href="sources.html">来源与核对日期</a> · <a href="limitations.html">局限性</a> · <a href="https://github.com/bearkid6/stop-spam-calls-cn">仓库</a></p>
  </div>
</footer>
</body>
</html>
"""


def page_index(bundle: dict) -> str:
    cards = []
    for book in bundle["playbooks"]["items"]:
        cards.append(
            f'''<a class="card" href="playbooks.html#{esc(book["id"])}"><strong>{esc(book["title"])}</strong><span>{esc(book["lead"])}</span></a>'''
        )
    quick = """
<ol class="steps">
  <li class="step"><h3>先看像不像诈骗</h3><p>要求转账、验证码、共享屏幕，或自称公检法、银行客服，拨打 110。只是拿不准，拨打 96110。不要先写删除信给一个不明号码。</p></li>
  <li class="step"><h3>按骚扰从哪来，打开对应清单</h3><p>注册过的商家、贷款催收、不认识的推销、短信，步骤不一样。清单在「按来源处理」。</p></li>
  <li class="step"><h3>手机拉黑，并开通运营商拦截</h3><p>移动发 KTFSR 到 10086，电信发 KTFSR 到 10001，联通打 10010。这是已核对的免费基础服务。系统菜单见「官方渠道」。</p></li>
  <li class="step"><h3>向 12321 举报</h3><p>网站或微信公众号「12321受理中心」。垃圾短信不要改原文。助手 App 按官网文字目前只支持安卓。</p></li>
  <li class="step"><h3>只有知道对方是谁，才生成文书</h3><p>在「文书生成」里填写，复制或下载。你自己贴到对方的官方邮箱或受理网站。本站不发送。</p></li>
</ol>
"""
    return f"""
<p class="lede">给被营销电话、催收电话或垃圾短信打扰，或者担心号码被拿去倒卖的普通人。按骚扰从哪里来，做官方渠道里已经写明的事，并在需要时自己生成一封删除、停营销或投诉的草稿。</p>
<div class="callout danger"><p>本站不是行政机关，也不能保证电话会停。骚扰来自换号拨打的黑灰产时，删除请求很可能没有人收。遇到诈骗打 110。</p></div>
<h2>能帮你做的</h2>
<ul class="clean">
  <li class="panel">把事情分成几类，每类给出可以按顺序做的步骤，并链到官方页面。</li>
  <li class="panel">汇总三大运营商的骚扰电话拒接、12321、一证通查、电信用户申诉、手机系统拦截和 110 / 96110。每条有网址和核对日期。</li>
  <li class="panel">根据《个人信息保护法》的原文，生成三份措辞保守的文书草稿。法条附在文末，方便你和对方核对。</li>
</ul>
<h2>不能帮你做的</h2>
<ul class="clean">
  <li class="panel">不能删除黑灰产手里的数据，也不能代替警察追回已经转出的钱。</li>
  <li class="panel">不能提供付费“删数据”服务，也不建议你购买这类服务。</li>
  <li class="panel">不能把不确定的菜单、电话和短信代码写成事实。核对不到的，写在「来源与核对」的未核实列表里。</li>
</ul>
<h2>五分钟内可以开始</h2>
{quick}
<h2>我遇到的是哪一种</h2>
<div class="card-grid">{''.join(cards)}</div>
<p class="meta">目录：<a href="playbooks.html">按来源处理</a> · <a href="channels.html">官方渠道</a> · <a href="generator.html">文书生成</a> · <a href="laws.html">法条</a> · <a href="limitations.html">局限性</a> · <a href="sources.html">来源与核对</a></p>
"""


def page_playbooks(bundle: dict) -> str:
    sources = bundle["sources"]
    common = []
    for step in bundle["playbooks"]["common_steps"]:
        common.append(
            f'<li class="step"><h3>{esc(step["title"])}</h3><p>{esc(step["detail"])}</p>{linkify(sources, step["source_ids"])}</li>'
        )
    blocks = [
        f'<p class="lede">{esc(bundle["playbooks"]["common_title"])}。下面每一步都能点开来源。菜单和热线以你当天打开的官方页面为准。</p>',
        f'<ol class="steps">{"".join(common)}</ol>',
        '<h2>按来源继续</h2>',
        '<ul class="toc">'
        + "".join(
            f'<li><a href="#{esc(book["id"])}">{esc(book["title"])}</a></li>'
            for book in bundle["playbooks"]["items"]
        )
        + "</ul>",
    ]
    for book in bundle["playbooks"]["items"]:
        steps = []
        for step in book["steps"]:
            steps.append(
                f'<li class="step"><h3>{esc(step["title"])}</h3><p>{esc(step["detail"])}</p>{linkify(sources, step["source_ids"])}</li>'
            )
        alert = ""
        if book.get("alert"):
            alert = f'<div class="callout danger"><p>{esc(book["alert"])}</p></div>'
        blocks.append(
            f'<section class="channel" id="{esc(book["id"])}"><h2>{esc(book["title"])}</h2><p>{esc(book["lead"])}</p>{alert}<ol class="steps">{"".join(steps)}</ol></section>'
        )
    return "\n".join(blocks)


def page_channels(bundle: dict) -> str:
    sources = bundle["sources"]
    toc = '<ul class="toc">' + "".join(
        f'<li><a href="#{esc(group["id"])}">{esc(group["title"])}</a></li>'
        for group in bundle["channels"]["groups"]
    ) + "</ul>"
    parts = [
        '<p class="lede">只收录本次打开过官方页面、或从官方页面脚本和公报里读到原文的渠道。状态为「部分核对」的条目，正文里写了哪一句没有复核。</p>',
        toc,
    ]
    for group in bundle["channels"]["groups"]:
        parts.append(f'<h2 id="{esc(group["id"])}">{esc(group["title"])}</h2>')
        parts.append(f'<p>{esc(group["intro"])}</p>')
        for item in group["items"]:
            status = "verified"
            for sid in item["source_ids"]:
                if source_map(sources)[sid]["status"] != "verified":
                    status = "partial"
            label = "已核对" if status == "verified" else "部分核对"
            steps = "".join(f"<li>{esc(step)}</li>" for step in item["steps"])
            links = []
            for sid in item["source_ids"]:
                src = source_map(sources)[sid]
                links.append(
                    f'<li><a href="{esc(src["url"])}" rel="noopener noreferrer">{esc(src["title"])}</a>'
                    f'<span class="meta"> · {esc(src["publisher"])} · 核对 {esc(src["checked_on"])}</span></li>'
                )
            parts.append(
                f'''<article class="channel" id="{esc(item["id"])}">
<header><h3>{esc(item["name"])}</h3><p><span class="tag {status}">{label}</span> {esc(item["service"])}</p></header>
<p>{esc(item["summary"])}</p>
<ol class="small-list">{steps}</ol>
{phone_links(item["phones"])}
<p>{esc(item["limits"])}</p>
<ul class="small-list">{"".join(links)}</ul>
</article>'''
            )
    return "\n".join(parts)


def page_laws(bundle: dict) -> str:
    by_instrument = {item["id"]: item for item in bundle["laws"]["instruments"]}
    parts = [
        '<p class="lede">下面是文书和清单里引用的条款，按官方公布文本抄录，没有用省略号删节。完整法律不在这里重印，请打开来源页核对上下文。</p>',
        '<div class="callout"><p>本页不是法律意见。条款能否用在你的事情上，由个人信息处理者和履行保护职责的部门判断。</p></div>',
    ]
    current = None
    for article in bundle["laws"]["articles"]:
        instrument = by_instrument[article["instrument"]]
        if current != instrument["id"]:
            current = instrument["id"]
            src = source_map(bundle["sources"])[instrument["source_id"]]
            parts.append(
                f'<h2>{esc(instrument["name"])}</h2>'
                f'<p class="meta">{esc(instrument["citation"])}</p>'
                f'<p>{esc(instrument["note"])} <a href="{esc(src["url"])}" rel="noopener noreferrer">打开官方文本</a></p>'
            )
        parts.append(
            f'<article class="panel" id="{esc(article["id"])}"><h3>{esc(article["number"])}</h3>'
            f'<div class="letter">{esc(article["text"])}</div></article>'
        )
    return "\n".join(parts)


def page_limitations(bundle: dict) -> str:
    data = bundle["limitations"]
    items = []
    for index, item in enumerate(data["items"], start=1):
        items.append(
            f'<li class="step"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></li>'
        )
    return (
        f'<p class="lede">{esc(data["lead"])}</p>'
        f'<ol class="steps">{"".join(items)}</ol>'
        '<p>更细的未核实项目在 <a href="sources.html#unverified">来源与核对</a>。</p>'
    )


def page_sources(bundle: dict) -> str:
    rows = []
    for item in bundle["sources"]["items"]:
        status = "已核对" if item["status"] == "verified" else "部分核对"
        rows.append(
            "<tr>"
            f'<td><a href="{esc(item["url"])}" rel="noopener noreferrer">{esc(item["title"])}</a>'
            f'<div class="meta">{esc(item["publisher"])}</div></td>'
            f"<td>{esc(item['used_for'])}</td>"
            f'<td><span class="tag {esc(item["status"])}">{status}</span><div class="meta">{esc(item["checked_on"])}</div></td>'
            f"<td>{esc(item['note'])}</td>"
            "</tr>"
        )
    unverified = []
    for item in bundle["sources"]["unverified"]:
        unverified.append(
            f'<article class="panel" id="{esc(item["id"])}"><h3>{esc(item["item"])}</h3>'
            f'<p>{esc(item["checked"])}</p><p><strong>结论：</strong>{esc(item["result"])}</p></article>'
        )
    return f"""
<p class="lede">核对日期统一为 {CHECKED}。打开链接，看标题和关键句子是否还在。变了就改 <code>data/</code> 里的对应条目，不要只改网页。</p>
<div class="table-scroll">
<table>
<caption class="meta">官方来源。在新窗口打开，本站不嵌入这些网站。</caption>
<thead><tr><th scope="col">来源</th><th scope="col">用在哪里</th><th scope="col">状态</th><th scope="col">核对时看到的限度</th></tr></thead>
<tbody>
{''.join(rows)}
</tbody>
</table>
</div>
<h2 id="unverified">未能核实</h2>
<p>这些项目不是事实缺口可以拿想象填上。第一版要么不写成步骤，要么在步骤旁边标明未能核实。</p>
{''.join(unverified)}
"""


def page_generator(bundle: dict) -> str:
    options = []
    static_letters = []
    laws = bundle["laws"]["articles"]
    laws_by_id = {article["id"]: article for article in laws}
    for index, template in enumerate(bundle["templates"]["templates"]):
        checked = " checked" if index == 0 else ""
        options.append(
            f'<label><input type="radio" name="template" value="{esc(template["id"])}"{checked}>'
            f'<span><strong>{esc(template["title"])}</strong><br><span class="muted">{esc(template["short"])}</span></span></label>'
        )
        placeholders = {
            "{{org}}": "【对方机构名称】",
            "{{org_contact_line}}": "对方联系方式：【电话、邮箱或 App 内入口】",
            "{{authority}}": "【收件单位】",
            "{{user_name}}": "【你的姓名，可不填全名】",
            "{{user_phone}}": "【你的手机号】",
            "{{user_other}}": "【其他联系方式，可不填】",
            "{{numbers}}": "【对方来电或短信的号码】",
            "{{when}}": "【大致时间】",
            "{{facts}}": "【用你自己的话写经过，不要编造】",
            "{{relation}}": "【你和对方的关系】",
            "{{prior}}": "【你已经向对方或平台做过什么】",
            "{{date}}": "【日期】",
        }
        blocks = []
        for block in template["blocks"]:
            text = block
            for key, label in placeholders.items():
                text = text.replace(key, label)
            blocks.append(text)
        appendix = ["附：本函所引法条原文"]
        for law_id in template["law_ids"]:
            article = laws_by_id[law_id]
            appendix.append(article["number"] + " " + article["text"])
        static_letters.append(
            f'<h3>{esc(template["title"])}</h3><div class="letter">{esc(chr(10).join(blocks + ["", *appendix]))}</div>'
        )
    payload = {
        "templates": bundle["templates"]["templates"],
        "laws": laws,
        "disclaimer": bundle["templates"]["disclaimer"],
    }
    payload_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    relations = [
        "曾经注册、购买或留下过联系方式",
        "有过借贷或正在履约，对方在联系本人",
        "没有注册、购买或借贷",
        "不清楚",
    ]
    relation_options = "".join(f'<option>{esc(item)}</option>' for item in relations)
    return f"""
<p class="lede">填写下面的空，生成一份可以复制或下载的草稿。所有文字都在这台设备的浏览器里拼出来。</p>
<div class="callout ok"><p>{esc(bundle["templates"]["disclaimer"])} 本页没有统计代码，不加载外部字体、脚本或图片，也不会把表单提交到任何服务器。</p></div>
<div class="layout-2">
<form class="gen" id="letter-form" action="#" autocomplete="off">
  <fieldset class="choice">
    <legend>选择文书</legend>
    {''.join(options)}
  </fieldset>
  <p id="template-when" class="panel"></p>
  <div class="field"><label for="org">对方机构名称 <span class="req" id="org-req">删除和停营销时必填</span></label><input id="org" name="org" maxlength="80" autocomplete="organization"></div>
  <div class="field"><label for="org_contact">对方的官方联系方式</label><input id="org_contact" name="org_contact" maxlength="120" placeholder="隐私政策里的邮箱、客服电话或 App 名称"><p class="help">只填你自己在官方页面上看到的联系方式。</p></div>
  <div class="field" id="authority-field"><label for="authority">投诉收件单位 <span class="req">投诉稿必填</span></label><input id="authority" name="authority" maxlength="80" placeholder="例如：12321网络不良与垃圾信息举报受理中心"></div>
  <div class="field"><label for="user_name">你的姓名</label><input id="user_name" name="user_name" maxlength="40" autocomplete="name"><p class="help">可以只写姓。不想留名也可以空着。</p></div>
  <div class="field"><label for="user_phone">你的手机号</label><input id="user_phone" name="user_phone" maxlength="20" inputmode="tel" autocomplete="tel"></div>
  <div class="field"><label for="user_other">其他联系方式</label><input id="user_other" name="user_other" maxlength="80" autocomplete="email"></div>
  <div class="field"><label for="numbers">对方的来电或短信号码</label><input id="numbers" name="numbers" maxlength="80"></div>
  <div class="field"><label for="when">大致时间</label><input id="when" name="when" maxlength="80" placeholder="例如：2026年12月起，几乎每天"></div>
  <div class="field"><label for="relation">你和对方的关系</label><select id="relation" name="relation">{relation_options}</select></div>
  <div class="field"><label for="facts">发生了什么 <span class="req">必填</span></label><textarea id="facts" name="facts" maxlength="2000" required></textarea><p class="help">写你确实遇到的号码、频率和对方说了什么。不要写完整身份证号、银行卡号、验证码。</p></div>
  <div class="field" id="prior-field"><label for="prior">你已经做过什么</label><textarea id="prior" name="prior" maxlength="800" placeholder="例如：12月10日在 App 里关闭了营销通知，仍接到电话。"></textarea></div>
  <div class="field"><label for="date">日期</label><input id="date" name="date" maxlength="40"></div>
  <label class="checkline"><input type="checkbox" name="ack" id="ack"><span>我知道这不是法律意见。事实由我自己负责。我不会把证件号、银行卡号或验证码写进去。</span></label>
  <ul id="form-errors" class="error"></ul>
  <ul id="form-warnings" class="error"></ul>
  <div class="actions">
    <button type="button" id="copy-letter">复制文书</button>
    <button type="button" id="download-letter">下载 txt</button>
    <button type="button" class="secondary" id="clear-form">清空</button>
  </div>
  <p id="form-status" role="status" aria-live="polite"></p>
</form>
<section>
  <h2>预览</h2>
  <article class="letter" id="preview" aria-live="polite"></article>
</section>
</div>
<script type="application/json" id="doc-data">{payload_json}</script>
<script src="js/generator.js"></script>
<h2 class="no-print">没有打开脚本时，仍可抄这三份结构</h2>
<p class="no-print">把方括号里的提示换成你的情况。法条原文与「法条」页相同。</p>
{''.join(static_letters)}
"""


PAGES = {
    "index.html": ("先做你还能做的几步", page_index),
    "playbooks.html": ("按骚扰来源处理", page_playbooks),
    "channels.html": ("官方渠道", page_channels),
    "laws.html": ("引用的法条", page_laws),
    "limitations.html": ("这套办法的限度", page_limitations),
    "sources.html": ("来源与核对日期", page_sources),
    "generator.html": ("文书生成", page_generator),
}


def build_into(target: Path, bundle: dict) -> None:
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    (target / "css").mkdir()
    (target / "js").mkdir()
    (target / "data").mkdir()
    shutil.copy(SITE / "css" / "style.css", target / "css" / "style.css")
    shutil.copy(SITE / "js" / "generator.js", target / "js" / "generator.js")
    shutil.copy(SITE / "favicon.svg", target / "favicon.svg")
    for name in ("laws.json", "templates.json", "channels.json", "playbooks.json", "sources.json", "limitations.json"):
        shutil.copy(DATA / name, target / "data" / name)
    (target / ".nojekyll").write_text("", encoding="utf-8")
    for filename, (title, renderer) in PAGES.items():
        (target / filename).write_text(layout(title, renderer(bundle), filename), encoding="utf-8")
    urls = "\n".join(f"{BASE}/{name}" for name in PAGES)
    (target / "sitemap.xml").write_text(
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
        "<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n"
        + "\n".join(f"  <url><loc>{html.escape(url)}</loc></url>" for url in urls.splitlines())
        + "\n</urlset>\n",
        encoding="utf-8",
    )


def _tree_diff(left: Path, right: Path) -> list[str]:
    if not right.exists():
        return ["docs/ 不存在"]
    diffs: list[str] = []

    def walk(a: Path, b: Path) -> None:
        compared = filecmp.dircmp(a, b)
        for name in compared.left_only:
            diffs.append(f"仅构建结果有：{name}")
        for name in compared.right_only:
            diffs.append(f"仅 docs 有：{name}")
        for name in compared.diff_files:
            diffs.append(f"内容不同：{a.name}/{name}")
        for name in compared.common_dirs:
            walk(a / name, b / name)

    walk(left, right)
    return diffs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="rebuild elsewhere and fail if docs/ is stale")
    args = parser.parse_args()
    bundle = {
        "laws": load("laws.json"),
        "templates": load("templates.json"),
        "channels": load("channels.json"),
        "playbooks": load("playbooks.json"),
        "sources": load("sources.json"),
        "limitations": load("limitations.json"),
    }
    validate(bundle)
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp) / "docs"
            build_into(fresh, bundle)
            diffs = _tree_diff(fresh, DOCS)
            if diffs:
                raise SystemExit(
                    "docs/ 与数据不一致。请运行 python3 scripts/build.py 后一并提交。\n"
                    + "\n".join(diffs)
                )
        print("docs/ matches data/")
        return
    build_into(DOCS, bundle)
    print(f"wrote {DOCS}")


if __name__ == "__main__":
    main()
