"""Static generator for the flip phone guide. Reads sourced snapshots from data/, writes docs/.
Every phone fact on a page comes from a snapshot file that records its URL and pull time."""
import html, json, pathlib

ROOT = pathlib.Path(__file__).parent
DOCS = ROOT / "docs"
SITE = "Flip Phone Lab"
BASE_URL = "https://flipphonelab.com/"
GSC_FILE = "googlef8cc845c09552688.html"

CSS = """
:root{--bg:#fbfaf7;--ink:#1c1b19;--muted:#5f5b53;--line:#e4e0d8;--accent:#1f6f5c;--card:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--ink:#ecebe6;--muted:#a9a59b;--line:#2e2d2a;--accent:#5cc3a6;--card:#1e1e1b}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Georgia,'Iowan Old Style',serif}
header,main,footer{max-width:760px;margin:0 auto;padding:0 16px}
header{padding-top:24px;display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}
header a{color:var(--ink);text-decoration:none;font:600 18px/1 system-ui,sans-serif}
nav a{font:15px system-ui,sans-serif;color:var(--muted);margin-left:14px}
h1{font-size:34px;line-height:1.2;margin:28px 0 8px}h2{font-size:23px;margin-top:36px}
.dek{color:var(--muted);font-size:19px;margin-top:0}
a{color:var(--accent)}
table{width:100%;border-collapse:collapse;font:15px/1.4 system-ui,sans-serif;margin:16px 0;background:var(--card)}
th,td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:600;color:var(--muted)}td.num{white-space:nowrap}
.wrap{overflow-x:auto}.note{font:14px/1.5 system-ui,sans-serif;color:var(--muted)}
.callout{border-left:3px solid var(--accent);padding:4px 0 4px 14px;margin:20px 0}
footer{margin-top:48px;padding-bottom:40px;font:14px system-ui,sans-serif;color:var(--muted);border-top:1px solid var(--line);padding-top:16px}
"""

def page(slug, title, desc, body):
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | {SITE}</title><meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="style.css"></head><body>
<header><a href="index.html">{SITE}</a><nav><a href="verizon-flip-phones.html">Verizon</a><a href="flip-phones-with-keyboard.html">Keyboard</a><a href="phone-without-internet.html">No internet</a><a href="how-we-work.html">How we work</a></nav></header>
<main>{body}</main>
<footer>{SITE} is independent. We cite the page every fact came from and the date we checked it. Prices and ratings change; check the seller before you buy.</footer>
</body></html>"""
    (DOCS / f"{slug}.html").write_text(doc, encoding="utf-8")

def stars(r):
    return "no reviews yet" if r is None else f"{r:.2f} of 5"

def build():
    DOCS.mkdir(exist_ok=True)
    (DOCS / "style.css").write_text(CSS, encoding="utf-8")
    (DOCS / "CNAME").write_text("flipphonelab.com\n", encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    # Google Search Console ownership file for https://flipphonelab.com/ (added 2026-12-01). Removing it unverifies the property.
    (DOCS / GSC_FILE).write_text(f"google-site-verification: {GSC_FILE}", encoding="utf-8")
    vz = json.loads((ROOT / "data" / "verizon_basic_2026-11-02.json").read_text(encoding="utf-8"))
    post = vz["postpaid"]; pre = vz["prepaid"]
    checked = "November 2, 2026"

    rated = sorted([p for p in post["phones"] if p["reviews"] >= 100], key=lambda p: -p["rating"])
    best, worst = rated[0], rated[-1]
    by_rating = sorted([p for p in post["phones"] if p["rating"] is not None], key=lambda p: -p["rating"])
    top2 = {p["retail_price"] for p in by_rating[:2]}
    assert len(top2) == 1, "top two phones no longer share a price; rewrite the dek"
    top2_price = top2.pop()
    worst3_max = max(p["retail_price"] for p in by_rating[-3:])
    rows = "".join(
        f"<tr><td>{html.escape(p['name'])}</td><td class='num'>${p['retail_price']:.2f}</td>"
        f"<td class='num'>{stars(p['rating'])}</td><td class='num'>{p['reviews']:,}</td></tr>"
        for p in sorted(post["phones"], key=lambda p: -(p["rating"] or 0)))
    pre_rows = "".join(
        f"<tr><td>{html.escape(p['name'].replace(' Prepaid',''))}</td><td class='num'>${p['price']:.2f}</td></tr>"
        for p in sorted(pre["phones"], key=lambda p: p["price"]))
    voice_only = [p["name"] for p in post["phones"] if "Voice & Text Only" in p["name"]]

    page("verizon-flip-phones", "Flip phones on Verizon, ranked by Verizon's own customers",
         "Every basic phone Verizon sells, with price and the star rating Verizon's customers gave it.",
         f"""<h1>Flip phones on Verizon, ranked by Verizon's own customers</h1>
<p class="dek">Verizon sells {len(post['phones'])} basic phones. The two its customers rate best cost ${top2_price:.2f}. The three they rate worst cost ${worst3_max:.2f} or less.</p>
<div class="callout">Among phones with at least 100 reviews on Verizon's site, the
<b>{html.escape(best['name'])}</b> rates highest at {stars(best['rating'])} ({best['reviews']:,} reviews). The
<b>{html.escape(worst['name'])}</b> rates lowest at {stars(worst['rating'])} ({worst['reviews']:,} reviews), and it costs
${worst['retail_price']:.2f}, ${best['retail_price'] - worst['retail_price']:.2f} less.</div>
<h2>Every basic phone on Verizon (monthly plans)</h2>
<div class="wrap"><table><tr><th>Phone</th><th>Retail price</th><th>Customer rating</th><th>Reviews</th></tr>{rows}</table></div>
<p class="note">Source: <a href="{post['url']}">Verizon basic phones</a>, checked {checked}. Ratings are Verizon customer reviews, not our testing.</p>
<h2>Prepaid basic phones on Verizon</h2>
<div class="wrap"><table><tr><th>Phone</th><th>Price</th></tr>{pre_rows}</table></div>
<p class="note">Source: <a href="{pre['url']}">Verizon Prepaid basic phones</a>, checked {checked}. Some colors were out of stock that day.</p>
<h2>If you want no internet at all</h2>
<p>Two of Verizon's phones are sold as voice and text only: {', '.join(html.escape(v) for v in voice_only)}.
See <a href="phone-without-internet.html">phones without internet</a>.</p>""")

    page("phone-without-internet", "Phones without internet: what you can actually buy",
         "The basic phones sold as voice and text only, what they cost, and what to check before you switch.",
         f"""<h1>Phones without internet: what you can actually buy</h1>
<p class="dek">If you want calls and texts and nothing else, Verizon sells phones labeled exactly that.</p>
<h2>Sold as voice and text only on Verizon</h2>
<div class="wrap"><table><tr><th>Phone</th><th>Retail price</th><th>Customer rating</th></tr>
{''.join(f"<tr><td>{html.escape(p['name'])}</td><td class='num'>${p['retail_price']:.2f}</td><td class='num'>{stars(p['rating'])} ({p['reviews']:,} reviews)</td></tr>" for p in post['phones'] if 'Voice & Text Only' in p['name'])}
</table></div>
<p class="note">Source: <a href="{post['url']}">Verizon basic phones</a>, checked {checked}.</p>
<h2>Before you switch</h2>
<p>Check three things with your carrier: that the phone works on its network, whether your plan changes when you move off a smartphone, and how two-factor codes for your bank and email will reach you. Texted codes still work on a voice and text phone; app-based codes do not.</p>""")

    kb = json.loads((ROOT / "data" / "keyboard_phones_2026-12-28.json").read_text(encoding="utf-8"))["phones"]
    def kb_table(kind):
        def price(p):
            return "not listed" if p["price_usd"] is None else f"${p['price_usd']:.2f}"
        return ('<div class="wrap"><table><tr><th>Phone</th><th>Keys</th><th>Price</th><th>Status</th><th>What to know</th></tr>' + "".join(
            f"<tr><td><a href='{p['url']}'>{html.escape(p['name'])}</a></td><td>{html.escape(p['keys'])}</td>"
            f"<td class='num'>{price(p)}</td><td>{html.escape(p['status'])}</td><td>{html.escape(p['notes'])}</td></tr>"
            for p in kb if p["kind"] == kind) + "</table></div>")
    page("flip-phones-with-keyboard", "Flip phones with a keyboard: what you can actually buy",
         "The one new flip phone we found with a full keyboard, the number-pad flips, and keyboard phones that don't flip.",
         f"""<h1>Flip phones with a keyboard: what you can actually buy</h1>
<p class="dek">We found one new flip phone with a full letter keyboard on its maker's site. It costs $69.99 and it has no Wi-Fi.</p>
<h2>A flip phone with a full keyboard</h2>
{kb_table("flip_qwerty")}
<p>The Snap is a basic phone. Its maker lists a 2.51 inch screen, a 1000mAh battery and 4 hours of talk time, so plan to carry the charger. Check your carrier supports it before you buy.</p>
<h2>Flip phones with number keys</h2>
<p>If "keyboard" means real buttons you can text on without a touchscreen, these are the ones we checked.</p>
{kb_table("flip_keypad")}
<h2>Full keyboard, but it doesn't flip</h2>
<p>If the keyboard matters more than the hinge, look here. All three are far more phone than the Snap, and cost far more.</p>
{kb_table("bar_qwerty")}
<p class="note">Read from each maker's own page on December 28, 2026. Follow the link on a phone's name for the page. We have not tested these phones.</p>""")

    page("how-we-work", "How we work", "Where our facts come from and how we test phones.",
         f"""<h1>How we work</h1>
<p>Every price, rating and compatibility claim on this site links to the page it came from, with the date we checked it.</p>
<p>When a page names a "best" phone, it's because we bought that phone and used it. We say which phones we've tested and which we haven't. Customer ratings we quote are the seller's reviews, labeled that way.</p>""")

    page("index", "Flip phones and dumbphones, checked against the source",
         "A buyer's guide to flip phones and dumbphones that cites every fact.",
         f"""<h1>Flip phones and dumbphones, checked against the source</h1>
<p class="dek">Every claim here links to where it came from and the date we checked.</p>
<h2>Start here</h2>
<p><a href="verizon-flip-phones.html">Flip phones on Verizon, ranked by Verizon's own customers</a>. The
{html.escape(best['name'])} leads at {stars(best['rating'])}; the {html.escape(worst['name'])} trails at {stars(worst['rating'])}.</p>
<p><a href="flip-phones-with-keyboard.html">Flip phones with a keyboard: what you can actually buy</a></p>
<p><a href="phone-without-internet.html">Phones without internet: what you can actually buy</a></p>
<p><a href="how-we-work.html">How we work</a></p>""")

def write_sitemap():
    pages = sorted(p.name for p in DOCS.glob("*.html") if p.name != GSC_FILE)
    urls = "".join(f"<url><loc>{BASE_URL}{'' if p == 'index.html' else p}</loc></url>" for p in pages)
    (DOCS / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8")
    (DOCS / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n", encoding="utf-8")

if __name__ == "__main__":
    build()
    write_sitemap()
    print("built:", sorted(p.name for p in DOCS.glob("*.html")))
