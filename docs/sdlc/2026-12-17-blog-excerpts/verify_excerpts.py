import html
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[3]
SITE = ROOT / "site"
sys.stdout.reconfigure(encoding="utf-8")

# title -> (must appear in the card, must appear only in the full article)
EXPECTED = {
    "你好，世界": (
        ["这是本博客的第一篇示例文章"],
        ["文章放在哪里", "公式演示"],
    ),
    "写作语法指南": (
        ["这篇文章演示本站支持的主要写作语法"],
        ["文字格式", "表格"],
    ),
    "深度学习理论笔记": (
        ["梯度下降对于线性可分数据"],
        ["定理 9.3.1"],
    ),
    "ESL第五章基展开和正则化": (
        ["超越线性模型", "各式各样的基滥用"],
        ["约束方法", "分段多项式与样条"],
    ),
    "MLP的张量表示及梯度推导": (
        ["代码部分", "这是多层感知机"],
        ["神经网络的结构"],
    ),
    "卷积模块的张量表示及梯度推导": (
        [],
        ["一维卷积", "现在定义参与运算的张量"],
    ),
    "注意力模块的张量表示及梯度推导": (
        [],
        ["自注意力", "前向过程"],
    ),
}

PAGES = [
    ("blog/index.html", 7, set(EXPECTED)),
    ("blog/archive/2025/index.html", 5, {
        "ESL第五章基展开和正则化",
        "深度学习理论笔记",
        "注意力模块的张量表示及梯度推导",
        "MLP的张量表示及梯度推导",
        "卷积模块的张量表示及梯度推导",
    }),
    ("blog/archive/2026/index.html", 2, {"你好，世界", "写作语法指南"}),
    ("blog/category/公告/index.html", 1, {"你好，世界"}),
    ("blog/category/教程/index.html", 1, {"写作语法指南"}),
]


def visible(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def cards_of(html_text: str):
    return re.findall(r'<article class="md-post md-post--excerpt">(.*?)</article>', html_text, re.S)


def parse_card(card: str):
    title_match = re.search(
        r'<h2[^>]*>\s*<a[^>]*class="toclink"[^>]*href="([^"]+)"[^>]*>(.*?)</a>\s*</h2>',
        card,
        re.S,
    )
    if not title_match:
        raise AssertionError("card has no title link: " + visible(card)[:120])
    title_href, title_html = title_match.group(1), title_match.group(2)
    title = visible(title_html)
    action = re.search(
        r'<nav class="md-post__action">\s*<a href="([^"]+)">\s*([^<]*)\s*</a>',
        card,
    )
    return title, title_href, action, card


def url_to_site_file(page_rel: str, href: str) -> Path:
    # page_rel is relative to site/, e.g. blog/index.html -> page URL .../blog/
    page_url = "https://example.test/" + page_rel.removesuffix("index.html")
    absolute = urljoin(page_url, href)
    path = unquote(urlsplit(absolute).path).lstrip("/")
    return SITE / path / "index.html"


errors = []

# Every Markdown source must have exactly one excerpt marker.
md_files = sorted((ROOT / "docs/blog/posts").glob("*.md"))
for path in md_files:
    count = path.read_text(encoding="utf-8").count("<!-- more -->")
    print("MARKER", path.name, count)
    if count != 1:
        errors.append(f"{path.name}: marker count {count} != 1")

all_details = {}
for rel, expected_count, expected_titles in PAGES:
    path = SITE / rel
    html_text = path.read_text(encoding="utf-8")
    cards = cards_of(html_text)
    print("PAGE", rel, "cards", len(cards), "bytes", path.stat().st_size)
    if len(cards) != expected_count:
        errors.append(f"{rel}: {len(cards)} cards != {expected_count}")
    titles = []
    for card in cards:
        title, title_href, action, _ = parse_card(card)
        titles.append(title)
        if title not in EXPECTED:
            errors.append(f"{rel}: unknown title {title!r}")
            continue
        if action is None:
            errors.append(f"{rel}: {title}: no 继续阅读 link")
        else:
            action_href, action_text = action.group(1), action.group(2).strip()
            if action_text != "继续阅读":
                errors.append(f"{rel}: {title}: action text {action_text!r}")
            if action_href != title_href:
                errors.append(f"{rel}: {title}: action href {action_href!r} != title href {title_href!r}")
            target = url_to_site_file(rel, action_href)
            if not target.is_file():
                errors.append(f"{rel}: {title}: target missing {target}")
            else:
                all_details.setdefault(title, target)
        must_have, must_not = EXPECTED[title]
        text = visible(card)
        for phrase in must_have:
            if phrase not in text:
                errors.append(f"{rel}: {title}: missing excerpt phrase {phrase!r}")
        for phrase in must_not:
            if phrase in text:
                errors.append(f"{rel}: {title}: later-body phrase leaked into card {phrase!r}")
    if set(titles) != expected_titles:
        errors.append(f"{rel}: titles mismatch: {sorted(set(titles) ^ expected_titles)}")
    print("  titles:", " | ".join(titles))

print()
print("DETAIL PAGES (full body must still contain the later phrases)")
for title, target in sorted(all_details.items()):
    text = visible(target.read_text(encoding="utf-8"))
    _, must_not = EXPECTED[title]
    for phrase in must_not:
        if phrase not in text:
            errors.append(f"detail {target.name}: missing full-body phrase {phrase!r}")
    if "md-post__action" in target.read_text(encoding="utf-8"):
        errors.append(f"detail {target.name}: has excerpt action link")
    print("DETAIL", title, "->", target.relative_to(SITE).as_posix(), "phrases", len(must_not), "OK")

if len(all_details) != 7:
    errors.append(f"expected 7 detail pages, got {len(all_details)}")

if errors:
    print("FAIL")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("PASS: excerpt cards, continue links, archives/categories and full detail pages verified.")
