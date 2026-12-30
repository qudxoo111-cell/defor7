#!/usr/bin/env python3
"""화덕의진심 블로그 빌드.

content/posts/*.json  ->  blog/<slug>.html, blog/index.html,
sitemap.xml, rss.xml, robots.txt, 그리고 index.html 의 최신글 영역.

사용법:  python3 tools/build.py        (저장소 루트에서 실행)
"""
import json, html, os, re, sys, pathlib, datetime
from email.utils import format_datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://www.de-for7.com"
BRAND = "한결 화덕의진심"
PHONE = "010-6481-0856"
KAKAO = "https://open.kakao.com/o/s9nDKwwi"
NAVER_BLOG = "https://blog.naver.com/sippi"
KST = datetime.timezone(datetime.timedelta(hours=9))

TODAY = os.environ.get("POST_DATE") or datetime.datetime.now(KST).date().isoformat()

REQUIRED = ["slug", "title", "date", "description", "category", "image", "image_alt", "body"]
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,80}$")


def esc(s):
    return html.escape(str(s or ""), quote=True)


def load_posts():
    posts, seen = [], set()
    for f in sorted((ROOT / "content" / "posts").glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        missing = [k for k in REQUIRED if not p.get(k)]
        if missing:
            sys.exit(f"{f.name}: 빠진 항목 {missing}")
        if not SLUG_RE.match(p["slug"]):
            sys.exit(f"{f.name}: slug 는 영문 소문자·숫자·하이픈만 ({p['slug']})")
        if p["slug"] in seen:
            sys.exit(f"{f.name}: slug 중복 {p['slug']}")
        if not (ROOT / p["image"]).exists():
            sys.exit(f"{f.name}: 이미지 없음 {p['image']}")
        datetime.date.fromisoformat(p["date"])
        if re.search(r"\d[\d,]*\s*(원|만원|만 원)", re.sub(r"<[^>]+>", "", p["body"])):
            sys.exit(f"{f.name}: 본문에 가격이 들어 있습니다. 가격은 쓰지 않습니다.")
        seen.add(p["slug"])
        p.setdefault("tags", [])
        # 날짜가 미래인 글은 그날(한국시간) 자동 실행 때 공개됩니다 (예약 게시)
        if p["date"] > TODAY:
            continue
        posts.append(p)
    posts.sort(key=lambda p: (p["date"], p.get("order", 0), p["slug"]), reverse=True)
    return posts


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Noto Sans KR',Arial,sans-serif;background:#f5f1ea;color:#1c1917;line-height:1.85;word-break:keep-all}
a{color:inherit}
img{max-width:100%;display:block}
.top{background:#15191d;color:#fff}
.top .in{max-width:1100px;margin:auto;padding:16px 22px;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
.logo{font-weight:900;font-size:22px;letter-spacing:-1px;text-decoration:none}
.logo small{display:block;font-size:10px;letter-spacing:2.5px;color:#ffb36b;font-weight:500;margin-top:-4px}
.top nav{display:flex;gap:22px;font-size:14px;font-weight:700;flex-wrap:wrap}
.top nav a{text-decoration:none;opacity:.9}
.wrap{max-width:820px;margin:auto;padding:40px 22px 70px}
.crumb{font-size:13px;color:#7b7168;margin-bottom:14px}
.crumb a{text-decoration:none}
.cat{display:inline-block;background:#ff8a1f;color:#1c1917;font-weight:800;font-size:12px;padding:4px 12px;border-radius:999px;margin-bottom:12px}
h1{font-size:34px;line-height:1.35;letter-spacing:-1.5px;margin-bottom:12px}
.meta{font-size:14px;color:#7b7168;margin-bottom:26px}
.hero{border-radius:20px;overflow:hidden;margin-bottom:8px;background:#ddd}
.hero img{width:100%;max-height:560px;object-fit:cover}
.cap{font-size:13px;color:#7b7168;margin-bottom:30px}
article h2{font-size:25px;letter-spacing:-1px;margin:42px 0 14px;line-height:1.4}
article h3{font-size:20px;margin:28px 0 10px}
article p{font-size:17px;margin-bottom:18px}
article ul,article ol{margin:0 0 20px 22px;font-size:17px}
article li{margin-bottom:6px}
article table{width:100%;border-collapse:collapse;margin:8px 0 24px;font-size:15px;background:#fff;border-radius:14px;overflow:hidden}
article th,article td{border-bottom:1px solid #e7e0d6;padding:11px 12px;text-align:left}
article th{background:#15191d;color:#fff;font-weight:700}
article figure{margin:26px 0}
article figure img{border-radius:16px;width:100%}
article figcaption{font-size:13px;color:#7b7168;margin-top:6px}
.tip{background:#fff1e3;border:1px solid #f0b27a;border-radius:16px;padding:18px 20px;margin:24px 0;font-size:16px}
.cta{background:#15191d;color:#fff;border-radius:22px;padding:30px;margin:46px 0 30px}
.cta h2{color:#fff;margin:0 0 8px;font-size:24px}
.cta p{color:#d5d5d5;font-size:16px;margin-bottom:18px}
.btns{display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-block;text-decoration:none;font-weight:900;border-radius:12px;padding:13px 22px;font-size:15px}
.btn.o{background:#ff8a1f;color:#111}.btn.y{background:#ffd400;color:#111}.btn.w{background:#fff;color:#111}
.tags{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 30px}
.tags span{background:#ebe3d6;border-radius:999px;padding:4px 12px;font-size:13px}
.more h2{font-size:22px;margin-bottom:16px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.card{background:#fff;border-radius:18px;overflow:hidden;text-decoration:none;border:1px solid rgba(0,0,0,.06);box-shadow:0 12px 30px rgba(0,0,0,.08);display:flex;flex-direction:column}
.card img{height:190px;width:100%;object-fit:cover}
.card .t{padding:16px 18px}
.card b{display:block;font-size:17px;line-height:1.45;margin-bottom:6px}
.card small{color:#7b7168;font-size:13px}
.foot{background:#0d1115;color:#bdbdbd;font-size:13px;padding:30px 22px;text-align:center;line-height:1.9}
.foot a{color:#fff}
.list-head{margin-bottom:26px}
.list-head p{color:#6d655d}
@media(max-width:820px){.grid{grid-template-columns:1fr}h1{font-size:27px}article h2{font-size:22px}}
"""


def head(title, desc, url, image, extra=""):
    img = f"{SITE}/{image}" if image else f"{SITE}/img/hero.jpg"
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="{BRAND} 블로그" href="{SITE}/rss.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
{extra}
</head>
<body>
<header class="top"><div class="in">
<a class="logo" href="/">{BRAND}<small>WOOD-FIRED OVEN</small></a>
<nav><a href="/">홈</a><a href="/blog/">화덕 블로그</a><a href="/#cases">시공사례</a><a href="/#consult">무료상담</a><a href="tel:{PHONE.replace('-','')}">전화 {PHONE}</a></nav>
</div></header>
"""


FOOT = f"""<footer class="foot">
<b style="color:#fff">{BRAND}</b> · 상호 한결 · 대표 임병태 · 사업자번호 141-19-02596<br>
인천광역시 남동구 청능대로 559, 4층 4376호 · 대표번호 <a href="tel:01064810856">{PHONE}</a> · qudxoo@daum.net<br>
<a href="/">홈페이지</a> · <a href="/blog/">화덕 블로그</a> · <a href="{NAVER_BLOG}" target="_blank" rel="noopener">네이버 블로그</a>
</footer>
</body>
</html>
"""


def card(p, prefix="/blog/"):
    return (f'<a class="card" href="{prefix}{esc(p["slug"])}.html">'
            f'<img src="/{esc(p["image"])}" alt="{esc(p["image_alt"])}" loading="lazy">'
            f'<div class="t"><b>{esc(p["title"])}</b><small>{esc(p["date"])} · {esc(p["category"])}</small></div></a>')


def post_page(p, posts):
    url = f"{SITE}/blog/{p['slug']}.html"
    ld = {
        "@context": "https://schema.org", "@type": "BlogPosting",
        "headline": p["title"], "description": p["description"],
        "image": [f"{SITE}/{p['image']}"], "datePublished": p["date"], "dateModified": p.get("updated", p["date"]),
        "author": {"@type": "Organization", "name": BRAND, "url": SITE},
        "publisher": {"@type": "Organization", "name": BRAND, "url": SITE},
        "mainEntityOfPage": url, "inLanguage": "ko-KR", "keywords": ", ".join(p["tags"]),
    }
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "화덕 블로그", "item": SITE + "/blog/"},
        {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}
    extra = ("<script type=\"application/ld+json\">" + json.dumps(ld, ensure_ascii=False) + "</script>\n"
             "<script type=\"application/ld+json\">" + json.dumps(crumb, ensure_ascii=False) + "</script>")
    same = [x for x in posts if x["slug"] != p["slug"] and x["category"] == p["category"]]
    others = [x for x in posts if x["slug"] != p["slug"] and x not in same]
    related = (same + others)[:3]
    tags = "".join(f"<span>#{esc(t)}</span>" for t in p["tags"])
    return (head(f"{p['title']} | {BRAND}", p["description"], url, p["image"], extra) + f"""
<main class="wrap">
<div class="crumb"><a href="/">홈</a> › <a href="/blog/">화덕 블로그</a> › {esc(p['category'])}</div>
<span class="cat">{esc(p['category'])}</span>
<h1>{esc(p['title'])}</h1>
<div class="meta">{esc(p['date'])} · {BRAND}</div>
<div class="hero"><img src="/{esc(p['image'])}" alt="{esc(p['image_alt'])}"></div>
<p class="cap">{esc(p['image_alt'])}</p>
<article>
{p['body']}
</article>
<div class="tags">{tags}</div>
<section class="cta">
<h2>우리 매장에 맞는 화덕, 상담받아 보세요</h2>
<p>매장 사진과 원하시는 화덕 종류를 보내주시면 크기와 설치 방법을 안내해 드립니다. 전국 방문 설치.</p>
<div class="btns"><a class="btn o" href="tel:01064810856">전화 {PHONE}</a><a class="btn y" href="{KAKAO}" target="_blank" rel="noopener">카카오톡 상담</a><a class="btn w" href="/#consult">무료상담 신청</a></div>
</section>
<section class="more"><h2>함께 보면 좋은 글</h2><div class="grid">{''.join(card(x) for x in related)}</div></section>
</main>
""" + FOOT)


def list_page(posts):
    url = f"{SITE}/blog/"
    desc = "피자화덕·가스화덕·생선구이 화덕 제작과 설치 정보. 호수별 크기, 제작 과정, 외장 마감, 설치 전 확인사항까지 한결 화덕의진심이 정리합니다."
    return (head(f"화덕 블로그 | 피자화덕·생선화덕 제작 정보 | {BRAND}", desc, url, "img/hero.jpg") + f"""
<main class="wrap" style="max-width:1100px">
<div class="list-head"><h1>화덕 블로그</h1><p>{esc(desc)}</p></div>
<div class="grid">{''.join(card(p) for p in posts)}</div>
</main>
""" + FOOT)


def sitemap(posts):
    today = datetime.datetime.now(KST).date().isoformat()
    newest = posts[0]["date"] if posts else today
    urls = [(SITE + "/", newest, "1.0"), (SITE + "/blog/", newest, "0.9")]
    urls += [(f"{SITE}/blog/{p['slug']}.html", p.get("updated", p["date"]), "0.8") for p in posts]
    body = "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>\n" for u, d, pr in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n'


def rss(posts):
    items = []
    for p in posts[:50]:
        d = datetime.datetime.fromisoformat(p["date"]).replace(hour=9, tzinfo=KST)
        url = f"{SITE}/blog/{p['slug']}.html"
        items.append(f"<item><title>{esc(p['title'])}</title><link>{url}</link><guid>{url}</guid>"
                     f"<pubDate>{format_datetime(d)}</pubDate><category>{esc(p['category'])}</category>"
                     f"<description>{esc(p['description'])}</description></item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f"<title>{BRAND} 화덕 블로그</title><link>{SITE}/blog/</link>"
            "<description>피자화덕·생선화덕 제작과 설치 정보</description><language>ko</language>"
            + "".join(items) + "</channel></rss>\n")


ROBOTS = f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n"


def inject_home(posts):
    f = ROOT / "index.html"
    s = f.read_text(encoding="utf-8")
    a, b = "<!--BLOG:START-->", "<!--BLOG:END-->"
    if a not in s or b not in s:
        sys.exit("index.html 에 BLOG:START/END 표시가 없습니다")
    cards = "".join(
        f'<a class="blog-card" href="blog/{esc(p["slug"])}.html"><img src="{esc(p["image"])}" alt="{esc(p["image_alt"])}" loading="lazy">'
        f'<div class="txt"><h3>{esc(p["title"])}</h3><p>{esc(p["description"])}</p><div class="domain">{esc(p["date"])} · {esc(p["category"])}</div></div></a>'
        for p in posts[:6])
    s = s[: s.index(a) + len(a)] + "\n" + cards + "\n" + s[s.index(b):]
    f.write_text(s, encoding="utf-8")


def main():
    posts = load_posts()
    out = ROOT / "blog"
    out.mkdir(exist_ok=True)
    keep = {p["slug"] + ".html" for p in posts} | {"index.html"}
    for old in out.glob("*.html"):
        if old.name not in keep:
            old.unlink()
    for p in posts:
        (out / f"{p['slug']}.html").write_text(post_page(p, posts), encoding="utf-8")
    (out / "index.html").write_text(list_page(posts), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(posts), encoding="utf-8")
    (ROOT / "rss.xml").write_text(rss(posts), encoding="utf-8")
    (ROOT / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    inject_home(posts)
    print(f"글 {len(posts)}개 빌드 완료")


if __name__ == "__main__":
    main()
