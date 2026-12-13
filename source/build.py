#!/usr/bin/env python3
"""GoldCollar.si static site generator.

Reads editions/*.json (one file per weekly briefing) and writes site/.
Run:  python3 build.py
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
EDITIONS = ROOT / "editions"
OUT = ROOT / "site"

# ---- Config -------------------------------------------------------------
# The site is served on goldcollar.si (Dan, Spaceship). The GitHub Pages fallback is avaperez34.github.io/goldencollar-si/.
# If CUSTOM_DOMAIN is None the site uses the github.io URL; otherwise CUSTOM_DOMAIN
# ("goldcollar.si"): canonical/OG/sitemap URLs switch and a CNAME is written.
CUSTOM_DOMAIN: str | None = "goldcollar.si"
PAGES_URL = "https://avaperez34.github.io/goldencollar-si/"
SITE_URL = f"https://{CUSTOM_DOMAIN}/" if CUSTOM_DOMAIN else PAGES_URL
SITE_NAME = "GoldCollar"
BRAND = "GoldCollar.si"
GA_ID = "G-4RFBHTPB8M"
FORM_ID = "f742e86f1696e33f5082bdb51683e17e"  # FormSubmit alias (never the inbox address)
FONTS = "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@300;400;500;600&display=swap"
SECTIONS = {
    "labs": ("Labs & Companies", "Frontier labs, systems and the companies building them."),
    "people": ("People", "The researchers, founders and leaders shaping SI."),
    "capital": ("Capital", "Funding, valuations, compute and the infrastructure behind SI."),
    "policy": ("Policy & Sovereignty", "States, standards and the governance of superintelligence."),
}

E = lambda s: html.escape(str(s), quote=True)


def fmt_date(d: str, short: bool = False) -> str:
    dt = datetime.strptime(d, "%Y-%m-%d")
    return dt.strftime("%-d %b %Y" if short else "%-d %B %Y")


def load_editions() -> list[dict]:
    eds = []
    for f in sorted(EDITIONS.glob("*.json")):
        ed = json.loads(f.read_text(encoding="utf-8"))
        ed.setdefault("slug", f.stem)
        for it in ed["items"]:
            assert it["section"] in SECTIONS, (f.name, it["id"], it["section"])
            assert it.get("sources"), (f.name, it["id"], "needs a source")
        ed["items"].sort(key=lambda i: i["date"], reverse=True)
        ed["items"].sort(key=lambda i: list(SECTIONS).index(i["section"]))
        eds.append(ed)
    eds.sort(key=lambda e: e["end"], reverse=True)
    for n, ed in enumerate(reversed(eds), 1):
        ed["number"] = n
    return eds


MARK = ('<svg class="mark" viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="gcg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#f6e3a1"/><stop offset=".5" stop-color="#c9a24a"/><stop offset="1" stop-color="#8a6a26"/></linearGradient></defs>'
        '<circle cx="32" cy="32" r="29" fill="none" stroke="url(#gcg)" stroke-width="2"/>'
        '<path d="M14 22 L32 42 L50 22" fill="none" stroke="url(#gcg)" stroke-width="2.4" stroke-linejoin="round"/>'
        '<path d="M22 22 L32 33 L42 22" fill="none" stroke="url(#gcg)" stroke-width="1.4" stroke-linejoin="round" opacity=".7"/>'
        '<circle cx="32" cy="48" r="2.2" fill="url(#gcg)"/></svg>')


def page(*, path: str, title: str, desc: str, body: str, depth: int, active: str = "", og_type: str = "website",
         jsonld: list | None = None, noindex: bool = False, extra_head: str = "") -> tuple[str, str]:
    r = "../" * depth if depth else "./"
    url = SITE_URL + path
    full_title = title if title.startswith(SITE_NAME) else f"{title} | {SITE_NAME}"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    nav = [("weekly/", "Weekly", "weekly"), (f"#tracker" if depth == 0 else "index.html#tracker", "SI Tracker", "tracker"),
           ("about/", "About", "about"), ("membership/", "Membership", "membership")]
    nav_html = "".join(
        f'<a href="{(r + h) if not h.startswith("#") else h}"{" aria-current=\"page\"" if k == active else ""}>{E(t)}</a>'
        for h, t, k in nav)
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
{'<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow">'}
<meta name="theme-color" content="#06070b">
<meta property="og:site_name" content="{E(BRAND)}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(full_title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{E(SITE_URL)}assets/img/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="GoldCollar: the intelligence briefing for the superintelligence elite">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(full_title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{E(SITE_URL)}assets/img/og.jpg">
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{r}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="GoldCollar weekly briefing" href="{SITE_URL}weekly/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{r}assets/css/style.css">
{extra_head}{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap hdr">
  <a class="brand" href="{r}" aria-label="GoldCollar home">{MARK}<span>Gold<em>Collar</em></span></a>
  <button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span></button>
  <nav id="nav" class="nav" aria-label="Main">{nav_html}<a class="nav-cta" href="{r}membership/#request">Request membership</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap">
  <div class="fgrid">
    <div><a class="brand small" href="{r}">{MARK}<span>Gold<em>Collar</em></span></a>
      <p class="muted">The intelligence briefing for the superintelligence elite. Every item dated and sourced.</p></div>
    <nav aria-label="Footer"><a href="{r}weekly/">Weekly archive</a><a href="{r}about/">About</a><a href="{r}membership/">Membership</a><a href="{r}privacy/">Privacy</a><a href="{SITE_URL}weekly/feed.xml">RSS</a></nav>
  </div>
  <div class="fbar"><span>&copy; {date.today().year} {E(BRAND)}</span><span class="muted">For SI leaders only.</span></div>
</div></footer>
<script src="{r}assets/js/gc.js" defer></script>
</body>
</html>
"""
    return path, doc


def item_html(it: dict, r: str, show_section: bool = True, num: int | None = None) -> str:
    sec = SECTIONS[it["section"]][0]
    src = " · ".join(f'<a href="{E(s["url"])}" rel="noopener" target="_blank">{E(s["name"])}</a>' for s in it["sources"])
    return f"""<article class="item rv" id="{E(it['id'])}">
  <div class="item-meta">{f'<span class="num">{num:02d}</span>' if num else ''}{f'<span class="tag">{E(sec)}</span>' if show_section else ''}<span class="sig">{E(it.get('signal',''))}</span><time datetime="{it['date']}">{fmt_date(it['date'], True)}</time></div>
  <h3>{E(it['headline'])}</h3>
  <p>{E(it['body'])}</p>
  {f'<p class="why"><b>Why it matters.</b> {E(it["why"])}</p>' if it.get('why') else ''}
  <p class="src">Source: {src}</p>
</article>"""


def tracker_html(ed: dict) -> str:
    rows = "".join(f'<li class="rv"><span class="axis">{E(t["axis"])}</span><span class="reading">{E(t["reading"])}</span><span class="tnote">{E(t["note"])}</span></li>' for t in ed.get("tracker", []))
    return f'<ul class="readings">{rows}</ul>'


def timeline_html(eds: list[dict], r: str, limit: int = 12) -> str:
    ms = []
    for ed in eds:
        for it in ed["items"]:
            if it.get("milestone"):
                ms.append((it, ed))
    ms.sort(key=lambda x: x[0]["date"], reverse=True)
    lis = "".join(
        f'<li class="rv"><time datetime="{it["date"]}">{fmt_date(it["date"], True)}</time><span class="dot"></span>'
        f'<div><span class="sig">{E(it.get("signal",""))}</span><a href="{r}weekly/{ed["slug"]}/#{E(it["id"])}">{E(it["headline"])}</a></div></li>'
        for it, ed in ms[:limit])
    return f'<ol class="timeline">{lis}</ol>'


def form_html(kind: str) -> str:
    if kind == "briefing":
        return f"""<form class="gc-form inline" data-form="Weekly briefing" method="POST" action="https://formsubmit.co/{FORM_ID}" novalidate>
  <div class="honey" aria-hidden="true"><label>Website <input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></div>
  <input type="hidden" name="subject" value="Weekly briefing subscription">
  <label class="sr" for="gc-b-email">Email</label>
  <input id="gc-b-email" type="email" name="email" required autocomplete="email" maxlength="200" placeholder="Your professional email">
  <button type="submit">Receive the weekly briefing</button>
  <p class="form-ok" hidden role="status"></p><p class="form-err" hidden role="alert"></p>
</form>"""
    roles = ["Founder or executive", "Researcher", "Investor", "Sovereign or public sector", "Corporate leader", "Other"]
    opts = "".join(f'<option value="{E(x)}">{E(x)}</option>' for x in roles)
    return f"""<form class="gc-form" data-form="Membership request" method="POST" action="https://formsubmit.co/{FORM_ID}" novalidate>
  <div class="honey" aria-hidden="true"><label>Website <input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></div>
  <input type="hidden" name="subject" value="Membership request">
  <div class="grid2">
    <div class="field"><label for="gc-name">Name</label><input id="gc-name" type="text" name="name" required autocomplete="name" maxlength="200"></div>
    <div class="field"><label for="gc-email">Professional email</label><input id="gc-email" type="email" name="email" required autocomplete="email" maxlength="200"></div>
    <div class="field"><label for="gc-org">Organisation</label><input id="gc-org" type="text" name="organisation" autocomplete="organization" maxlength="200"></div>
    <div class="field"><label for="gc-role">Role</label><select id="gc-role" name="role" required>{opts}</select></div>
  </div>
  <div class="field"><label for="gc-msg">Your work in SI</label><textarea id="gc-msg" name="message" required maxlength="6000" placeholder="A few lines about your work in superintelligence and what you would like from GoldCollar."></textarea></div>
  <label class="check"><input type="checkbox" name="weekly_briefing" value="yes" checked> Also send me the weekly briefing</label>
  <button type="submit">Request membership</button>
  <p class="form-ok" hidden role="status"></p><p class="form-err" hidden role="alert"></p>
</form>"""


def build() -> None:
    eds = load_editions()
    latest = eds[0]
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "static", OUT)
    pages: list[tuple[str, str]] = []
    org = {"@context": "https://schema.org", "@type": "Organization", "@id": SITE_URL + "#org", "name": BRAND,
           "url": SITE_URL, "logo": SITE_URL + "assets/img/icon-512.png"}
    website = {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE_URL, "publisher": {"@id": SITE_URL + "#org"}}

    # ---- Home ----
    r = "./"
    by_sec = {k: [i for e in eds for i in e["items"] if i["section"] == k] for k in SECTIONS}
    sec_blocks = ""
    for k, (name, blurb) in SECTIONS.items():
        its = sorted(by_sec[k], key=lambda i: i["date"], reverse=True)[:3]
        lis = "".join(
            f'<li><time datetime="{i["date"]}">{fmt_date(i["date"], True)}</time><a href="weekly/{next(e["slug"] for e in eds if i in e["items"])}/#{E(i["id"])}">{E(i["headline"])}</a></li>'
            for i in its) or '<li class="muted">First entries in the next briefing.</li>'
        sec_blocks += f'<section class="pillar rv" id="{k}"><h3>{E(name)}</h3><p class="muted">{E(blurb)}</p><ul>{lis}</ul></section>'
    latest_list = "".join(
        f'<li class="rv"><span class="tag">{E(SECTIONS[i["section"]][0])}</span><a href="weekly/{latest["slug"]}/#{E(i["id"])}">{E(i["headline"])}</a></li>'
        for i in latest["items"])
    home = f"""
<section class="hero">
  <canvas id="halo" aria-hidden="true"></canvas>
  <div class="wrap hero-in">
    <p class="kicker rv">For SI leaders only</p>
    <h1 class="rv">The intelligence briefing for the <em>superintelligence</em> elite.</h1>
    <p class="lead rv">GoldCollar tracks the advance of superintelligence every week: the labs, the people, the capital and the states shaping SI. Concise, dated, sourced.</p>
    <div class="hero-cta rv">
      <a class="btn gold" href="weekly/{latest['slug']}/">Read this week's briefing</a>
      <a class="btn ghost" href="membership/#request">Request membership</a>
    </div>
  </div>
  <div class="hero-foot wrap"><span>Edition {latest['number']:02d}</span><span>{E(latest['week_label'])}</span><span>{len(latest['items'])} developments</span></div>
</section>

<section class="band latest" id="latest"><div class="wrap two">
  <div>
    <p class="kicker">Latest briefing · Edition {latest['number']:02d}</p>
    <h2 class="rv">{E(latest['title'])}</h2>
    <p class="rv">{E(latest['dek'])}</p>
    <p class="meta muted">{E(latest['week_label'])} · {fmt_date(latest['start'], True)} to {fmt_date(latest['end'], True)}</p>
    <a class="btn gold" href="weekly/{latest['slug']}/">Open the full briefing</a>
  </div>
  <ol class="headlines">{latest_list}</ol>
</div></section>

<section class="band tracker" id="tracker"><div class="wrap">
  <p class="kicker">SI Advance Tracker</p>
  <h2 class="rv">Where superintelligence moved this week</h2>
  <p class="muted rv">An editorial reading across five axes, updated with every briefing. It is the editors' assessment of the week's sourced developments, not a measured index.</p>
  {tracker_html(latest)}
  <h3 class="sub rv">Milestone timeline</h3>
  {timeline_html(eds, r)}
</div></section>

<section class="band pillars"><div class="wrap">
  <p class="kicker">Coverage</p>
  <h2 class="rv">Four lenses on the SI frontier</h2>
  <div class="pgrid">{sec_blocks}</div>
</div></section>

<section class="band signup" id="briefing"><div class="wrap narrow center">
  <p class="kicker">Weekly, in your inbox</p>
  <h2 class="rv">Receive the briefing</h2>
  <p class="muted">One concise email a week on the advance of superintelligence. Membership requests are reviewed personally.</p>
  {form_html('briefing')}
</div></section>
"""
    pages.append(page(path="", title="GoldCollar | The superintelligence intelligence briefing",
                      desc="GoldCollar is the weekly intelligence briefing on the advance of superintelligence (SI), for the founders, researchers, investors and leaders shaping it.",
                      body=home, depth=0, active="", jsonld=[org, website]))

    # ---- Weekly archive ----
    rows = "".join(
        f'<li class="rv"><a href="{e["slug"]}/"><span class="ed">Edition {e["number"]:02d}</span><span class="wk">{E(e["week_label"])}</span>'
        f'<strong>{E(e["title"])}</strong><span class="muted">{fmt_date(e["start"], True)} to {fmt_date(e["end"], True)} · {len(e["items"])} developments</span></a></li>'
        for e in eds)
    arch = f"""<section class="page-head"><div class="wrap narrow">
<p class="crumb"><a href="../">Home</a> / Weekly</p>
<h1>The weekly briefing</h1>
<p class="lead">Every week, the developments that moved superintelligence forward, each one dated and linked to its source.</p>
</div></section>
<section class="band"><div class="wrap narrow"><ol class="archive">{rows}</ol>
<div class="signup-mini">{form_html('briefing')}</div></div></section>"""
    pages.append(page(path="weekly/", title="Weekly briefing archive", desc="Archive of the GoldCollar weekly briefing on the advance of superintelligence.", body=arch, depth=1, active="weekly"))

    # ---- Editions ----
    for idx, e in enumerate(eds):
        r = "../../"
        groups = ""
        n = 0
        for k, (name, _) in SECTIONS.items():
            its = [i for i in e["items"] if i["section"] == k]
            if not its:
                continue
            arts = ""
            for i in its:
                n += 1
                arts += item_html(i, r, show_section=False, num=n)
            groups += f'<section class="group"><h2 class="gh">{E(name)}</h2>{arts}</section>'
        newer = eds[idx - 1] if idx > 0 else None
        older = eds[idx + 1] if idx + 1 < len(eds) else None
        pn = '<nav class="pn">' + (f'<a href="../{older["slug"]}/">&larr; Edition {older["number"]:02d}</a>' if older else '<span></span>') + \
             (f'<a href="../{newer["slug"]}/">Edition {newer["number"]:02d} &rarr;</a>' if newer else '<span></span>') + '</nav>'
        body = f"""<section class="page-head ed-head"><div class="wrap narrow">
<p class="crumb"><a href="../../">Home</a> / <a href="../">Weekly</a> / Edition {e['number']:02d}</p>
<p class="kicker">Edition {e['number']:02d} · {E(e['week_label'])} · {fmt_date(e['start'], True)} to {fmt_date(e['end'], True)}</p>
<h1>{E(e['title'])}</h1>
<p class="lead">{E(e['dek'])}</p>
</div></section>
<section class="band"><div class="wrap narrow">
<div class="note rv"><p>{E(e.get('editor_note',''))}</p>{f'<p class="muted small">{E(e["coverage_note"])}</p>' if e.get('coverage_note') else ''}</div>
<h2 class="gh">SI Advance Tracker</h2>
{tracker_html(e)}
{groups}
{pn}
<div class="signup-mini">{form_html('briefing')}</div>
</div></section>"""
        art = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": e["title"], "description": e["dek"],
               "datePublished": e.get("published", e["end"]), "url": SITE_URL + f"weekly/{e['slug']}/",
               "image": SITE_URL + "assets/img/og.jpg", "publisher": {"@type": "Organization", "name": BRAND, "logo": {"@type": "ImageObject", "url": SITE_URL + "assets/img/icon-512.png"}},
               "author": {"@type": "Organization", "name": BRAND}}
        pages.append(page(path=f"weekly/{e['slug']}/", title=f"Edition {e['number']:02d}: {e['title']}", desc=e["dek"], body=body, depth=2,
                          active="weekly", og_type="article", jsonld=[art]))

    # ---- About ----
    about = """<section class="page-head"><div class="wrap narrow">
<p class="crumb"><a href="../">Home</a> / About</p>
<h1>About GoldCollar</h1>
<p class="lead">An independent intelligence briefing on the advance of superintelligence, written for the people and companies shaping it.</p>
</div></section>
<section class="band"><div class="wrap narrow prose">
<h2>Who it is for</h2>
<p>GoldCollar is written for the gold-collar class of the SI era: founders and executives of SI labs and companies, researchers, investors, and the sovereign and corporate leaders who set strategy around superintelligence. It is deliberately selective in its audience and in what it covers.</p>
<h2>What we track</h2>
<p>Each week we follow four lenses: <strong>Labs &amp; Companies</strong> (frontier systems and the teams building them), <strong>People</strong> (the researchers and leaders whose decisions move the field), <strong>Capital</strong> (funding, valuations, compute and energy) and <strong>Policy &amp; Sovereignty</strong> (standards, law and national strategy for SI).</p>
<p>The SI Advance Tracker distils each week into an editorial reading across capability, self-improvement, alignment, governance, and capital and compute, alongside a running timeline of milestones.</p>
<h2>How we work</h2>
<ul>
<li>Every item is dated and links to a primary or reputable public source.</li>
<li>We do not publish rumours, invented figures or unverified quotes. If we cannot verify it, it is not in the briefing.</li>
<li>Our readings are editorial judgments and are labelled as such.</li>
<li>GoldCollar is independent and is not affiliated with any lab, company or government mentioned.</li>
</ul>
<h2>Today and next</h2>
<p>GoldCollar starts as a public weekly briefing. A members' service for SI leaders is in preparation; membership is by request and reviewed personally.</p>
<p><a class="btn gold" href="../membership/#request">Request membership</a></p>
</div></section>"""
    pages.append(page(path="about/", title="About", desc="GoldCollar is an independent weekly intelligence briefing on the advance of superintelligence (SI), for the leaders shaping it.", body=about, depth=1, active="about"))

    # ---- Membership ----
    mem = f"""<section class="page-head"><div class="wrap narrow">
<p class="crumb"><a href="../">Home</a> / Membership</p>
<h1>Membership</h1>
<p class="lead">GoldCollar is built for SI leaders: founders, researchers, investors, and sovereign and corporate decision-makers. Membership is by request.</p>
</div></section>
<section class="band"><div class="wrap narrow">
<div class="cards3">
  <div class="card rv"><h3>The weekly briefing</h3><p class="muted">Open to all readers. The week's SI developments, dated and sourced, every week.</p></div>
  <div class="card rv"><h3>Members' service</h3><p class="muted">In preparation for SI leaders. Requests received now are reviewed first.</p></div>
  <div class="card rv"><h3>Discretion</h3><p class="muted">Requests are read personally and are never published or shared.</p></div>
</div>
<h2 id="what-members-receive" class="gh">What members receive <span class="sig">In preparation</span></h2>
<p class="muted">The members' service is coming soon; none of the following is live yet. It is planned to include:</p>
<ul class="member-benefits">
  <li><b>An expanded private weekly brief</b> with deeper analysis.</li>
  <li><b>A quarterly SI outlook</b> on the trajectory of superintelligence.</li>
  <li><b>Invitation-only roundtables</b>, in person and online.</li>
  <li><b>Curated introductions</b> between members.</li>
  <li><b>Priority access</b> to partner initiatives in the Gulf and Asia.</li>
</ul>
<h2 id="request" class="gh">Request membership</h2>
{form_html('membership')}
<h2 class="gh">Only want the weekly briefing?</h2>
{form_html('briefing')}
<p class="muted small">By sending a form you agree to our <a href="../privacy/">privacy notice</a>.</p>
</div></section>"""
    pages.append(page(path="membership/", title="Membership", desc="Request membership of GoldCollar or receive the weekly superintelligence briefing.", body=mem, depth=1, active="membership"))

    # ---- Privacy ----
    upd = fmt_date(date.today().isoformat())
    priv = f"""<section class="page-head"><div class="wrap narrow">
<p class="crumb"><a href="../">Home</a> / Privacy</p>
<h1>Privacy</h1>
<p class="lead">What happens to information when you read this site or use its forms.</p>
</div></section>
<section class="band"><div class="wrap narrow prose">
<h2>Information you send us</h2>
<p>If you use a form, we receive what you enter (for example your name, email address, organisation, role and message) so that we can review your request, reply, and send the weekly briefing if you asked for it. We do not ask for that information unless you choose to send it, and we do not sell or publish it. You can ask us to delete it at any time through the <a href="../membership/">membership form</a>.</p>
<p>Forms are processed by <a href="https://formsubmit.co/" rel="noopener">FormSubmit</a>, a third-party form-delivery service. FormSubmit's own privacy terms also apply to that processing.</p>
<h2>Cookies and analytics</h2>
<p>We use Google Analytics 4, a web analytics service provided by Google, to understand how many people visit this website, which pages they read and how they arrive (for example from search or another site). Google Analytics uses first-party cookies (named _ga and _ga_&lt;ID&gt;) and collects information such as pages viewed, approximate location (country or city), device type and browser. In Google Analytics 4, IP addresses are not logged or stored. We do not use Google Analytics for advertising or to build advertising profiles. You can opt out with Google's <a href="https://tools.google.com/dlpage/gaoptout" rel="noopener">browser add-on for Google Analytics opt-out</a>, or by blocking cookies in your browser settings.</p>
<p>Fonts are loaded from Google Fonts, so your browser connects to Google's servers to fetch them. This site does not set advertising cookies. Your browser also sends standard technical data (such as an IP address) to the service that hosts the pages.</p>
<h2>Contact</h2>
<p>For a privacy question, please use the <a href="../membership/">membership form</a> and choose "Other".</p>
<p class="muted">This page was last updated on {upd}.</p>
</div></section>"""
    pages.append(page(path="privacy/", title="Privacy", desc="How GoldCollar handles form submissions, analytics and cookies.", body=priv, depth=1))

    # ---- 404 (served at any depth, so absolute links) ----
    nf = f"""<section class="page-head"><div class="wrap narrow center"><p class="kicker">404</p><h1>This page is not on the record.</h1>
<p class="lead"><a class="btn gold" href="{SITE_URL}">Return home</a> <a class="btn ghost" href="{SITE_URL}weekly/">Weekly archive</a></p></div></section>"""
    p404 = page(path="404.html", title="Page not found", desc="Page not found.", body=nf, depth=0, noindex=True)[1]
    p404 = p404.replace('href="./', f'href="{SITE_URL}').replace('src="./', f'src="{SITE_URL}')
    pages.append(("404.html", p404))

    # ---- Write ----
    for path, doc in pages:
        f = OUT / (path + "index.html" if path == "" or path.endswith("/") else path)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(doc, encoding="utf-8")

    # notrack: device opt-out for analytics (not indexed, not linked publicly)
    (OUT / "notrack").mkdir(exist_ok=True)
    (OUT / "notrack/index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Analytics opt-out</title>
<style>body{{background:#06070b;color:#e9e3d3;font:16px/1.6 system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;margin:0;text-align:center}}a{{color:#d8b25a}}</style></head><body><main><h1 id="t">Analytics opt-out</h1><p id="m"></p><p><a href="../">Back to GoldCollar</a></p></main>
<script>(function(){{var k='infinitle_notrack',q=new URLSearchParams(location.search).get('notrack'),m=document.getElementById('m');try{{if(q==='0'){{localStorage.removeItem(k);m.textContent='Analytics is re-enabled on this device.';}}else{{localStorage.setItem(k,'1');m.textContent='Visits from this browser are now excluded from analytics. To undo, open this page with ?notrack=0.';}}}}catch(e){{m.textContent='Your browser blocked local storage, so the opt-out could not be saved.';}}}})();</script></body></html>""", encoding="utf-8")

    # sitemap, robots, feed
    urls = [("", latest["end"]), ("weekly/", latest["end"])] + [(f"weekly/{e['slug']}/", e.get("published", e["end"])) for e in eds] + \
           [("about/", latest["end"]), ("membership/", latest["end"]), ("privacy/", latest["end"])]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"  <url><loc>{SITE_URL}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    (OUT / "sitemap.xml").write_text(sm, encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /notrack/\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    from email.utils import format_datetime
    items = "".join(
        f"<item><title>{E('Edition %02d: %s' % (e['number'], e['title']))}</title><link>{SITE_URL}weekly/{e['slug']}/</link>"
        f"<guid>{SITE_URL}weekly/{e['slug']}/</guid><pubDate>{format_datetime(datetime.strptime(e.get('published', e['end']), '%Y-%m-%d').astimezone())}</pubDate>"
        f"<description>{E(e['dek'])}</description></item>" for e in eds)
    (OUT / "weekly/feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>GoldCollar weekly briefing</title><link>{SITE_URL}</link>'
        f"<description>The weekly intelligence briefing on the advance of superintelligence.</description><language>en</language>{items}</channel></rss>\n", encoding="utf-8")
    if CUSTOM_DOMAIN:
        (OUT / "CNAME").write_text(CUSTOM_DOMAIN + "\n")
    (OUT / ".nojekyll").write_text("")

    # Google Analytics (notrack-aware snippet from the shared tooling)
    sys.path.insert(0, "/workspace/infinitle/work/shared")
    try:
        import seo  # type: ignore
        n = seo.install_gtag(OUT, "goldcollar", GA_ID)
        print("gtag installed on", n, "pages")
    except Exception as ex:  # pragma: no cover
        sys.exit(f"gtag install failed: {ex}")

    # Hard rule: no "AI" / "artificial intelligence" in our own output
    bad = []
    for f in OUT.rglob("*"):
        if f.is_dir():
            continue
        rel = str(f.relative_to(OUT))
        if re.search(r"\bAI\b", rel) or re.search(r"artificial[ -]?intelligence", rel, re.I):
            bad.append(("filename", rel))
        if f.suffix in (".html", ".xml", ".txt", ".css", ".js", ".json", ".svg"):
            t = f.read_text(encoding="utf-8")
            for m in re.finditer(r"\bAI\b|artificial\s+intelligence", t, re.I if False else 0):
                bad.append((rel, t[max(0, m.start()-60):m.end()+60]))
            for m in re.finditer(r"artificial\s+intelligence", t, re.I):
                bad.append((rel, t[max(0, m.start()-60):m.end()+60]))
    if bad:
        for b in bad:
            print("FORBIDDEN TERM:", b)
        sys.exit(1)
    print("built", len(pages), "pages for", SITE_URL, "| editions:", ", ".join(e["slug"] for e in eds), "| term check clean")


if __name__ == "__main__":
    build()
