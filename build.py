"""Static generator for the flip phone guide. Reads sourced snapshots from data/, writes docs/.
Every phone fact on a page comes from a snapshot file that records its URL and pull time."""
import datetime, html, json, pathlib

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
nav a{font:15px system-ui,sans-serif;color:var(--muted);margin-left:14px;white-space:nowrap}
@media (max-width:480px){nav a{font-size:13.5px;margin:0 10px 0 0}nav a:last-child{margin-right:0}}
h1{font-size:34px;line-height:1.2;margin:28px 0 8px}h2{font-size:23px;margin-top:36px}
.dek{color:var(--muted);font-size:19px;margin-top:0}
a{color:var(--accent)}
table{width:100%;border-collapse:collapse;font:15px/1.4 system-ui,sans-serif;margin:16px 0;background:var(--card)}
th,td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:600;color:var(--muted)}td.num{white-space:nowrap}
.wrap{overflow-x:auto}.note{font:14px/1.5 system-ui,sans-serif;color:var(--muted)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.callout{border-left:3px solid var(--accent);padding:4px 0 4px 14px;margin:20px 0}
footer{margin-top:48px;padding-bottom:40px;font:14px system-ui,sans-serif;color:var(--muted);border-top:1px solid var(--line);padding-top:16px}
.finder fieldset{border:1px solid var(--line);background:var(--card);margin:0 0 12px;padding:8px 12px;min-width:0}
.finder legend{font:600 15px/1.4 system-ui,sans-serif;padding:0 4px}
.finder label{display:flex;gap:10px;align-items:flex-start;padding:6px 0;font:15px/1.4 system-ui,sans-serif;cursor:pointer}
.finder input{margin:2px 0 0;width:18px;height:18px;flex:none;accent-color:var(--accent)}
.finder :focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.finder button{font:15px system-ui,sans-serif;padding:8px 14px;background:var(--card);color:var(--ink);border:1px solid var(--line);cursor:pointer}
.phones{list-style:none;padding:0;margin:12px 0}
.phones li{border:1px solid var(--line);background:var(--card);padding:10px 12px;margin-bottom:10px;font:15px/1.45 system-ui,sans-serif;overflow-wrap:anywhere}
.phones h3{margin:0 0 4px;font-size:18px}.phones p{margin:3px 0}.why{border-left:3px solid var(--accent);padding-left:8px}
#status{font-weight:600}
"""

FINDER_JS = r"""
(function(){
var form=document.getElementById('finder'),all=document.getElementById('all'),fit=document.getElementById('fit'),
might=document.getElementById('might'),status=document.getElementById('status');
var cards=Array.prototype.slice.call(all.children);
var names={source:'Where you buy it',keys:'Keys',flip:'Flip',voice:'Internet',budget:'Budget'};
function answers(){var a={};Object.keys(names).forEach(function(k){a[k]=form.elements[k].value;});return a;}
function money(n){return '$'+n.toFixed(2);}
function check(c,a){
  var d=c.dataset,no=false,why=[],unknown=[],prices=[];
  if(a.source==='any'){['maker','monthly','prepaid'].forEach(function(k){if(d[k])prices.push([+d[k],k]);});}
  else if(d[a.source]){prices.push([+d[a.source],a.source]);why.push(a.source==='monthly'?'Verizon lists it on monthly plans':'Verizon lists it as prepaid');}
  else no=true;
  if(a.keys!=='any'){
    if(!d.keys)unknown.push('what keys it has');
    else if(d.keys===a.keys)why.push(a.keys==='qwerty'?'it has a full letter keyboard':'it has a number keypad');
    else no=true;
  }
  if(a.flip!=='any'){
    if(!d.flip)unknown.push('whether it flips');
    else if(d.flip==='yes')why.push('it is a flip phone');
    else no=true;
  }
  if(a.voice!=='any'){
    if(d.voice)why.push('Verizon sells it as Voice & Text Only');
    else no=true;
  }
  if(a.budget!=='any'){
    var low=prices.slice().sort(function(x,y){return x[0]-y[0];})[0];
    if(!low)unknown.push('the price');
    else if(low[0]<=+a.budget){
      var label={maker:"on the maker's page",monthly:'at Verizon on monthly plans',prepaid:'at Verizon prepaid'}[low[1]];
      why.push('the price '+label+', '+money(low[0])+' (checked '+(low[1]==='maker'?d.makerDate:d.vzDate)+'), is within $'+a.budget);
    }else no=true;
  }
  return {no:no,why:why,unknown:unknown};
}
function count(a){return cards.filter(function(c){return !check(c,a).no;}).length;}
function phones(n){return n+(n===1?' phone':' phones');}
function update(){
  var a=answers(),asked=Object.keys(names).filter(function(k){return a[k]!=='any';});
  var nf=0,nm=0;
  cards.forEach(function(c){
    var r=check(c,a),w=c.querySelector('.why'),text=[];
    w.hidden=true;w.textContent='';
    if(!asked.length){all.appendChild(c);c.hidden=false;return;}
    if(r.no){all.appendChild(c);c.hidden=true;return;}
    c.hidden=false;
    if(r.why.length)text.push((r.unknown.length?'What matches: ':'Fits because ')+r.why.join('; ')+'.');
    if(r.unknown.length)text.push('We couldn\'t confirm '+r.unknown.join(' or ')+'. Check before you buy.');
    w.textContent=text.join(' ');w.hidden=false;
    if(r.unknown.length){might.appendChild(c);nm++;}else{fit.appendChild(c);nf++;}
  });
  document.getElementById('fit-head').hidden=!nf;
  document.getElementById('might-head').hidden=!nm;
  document.getElementById('all-head').hidden=!!asked.length;
  all.hidden=!!asked.length;
  if(!asked.length){status.textContent='Showing all '+phones(cards.length)+'. Pick an answer to narrow the list.';return;}
  if(nf){status.textContent=phones(nf)+(nf===1?' fits':' fit')+' your answers.'+(nm?' '+nm+' more might, but we couldn\'t confirm it.':'');return;}
  if(nm){status.textContent='No phone is confirmed to fit your answers. '+phones(nm)+' might, but we couldn\'t confirm it.';return;}
  var culprits=asked.map(function(k){
    var b=answers();b[k]='any';var n=count(b);
    if(!n)return '';
    var picked=form.querySelector('input[name="'+k+'"]:checked').parentNode.textContent.trim();
    return names[k]+': "'+picked+'" (without it, '+phones(n)+' would show)';
  }).filter(Boolean);
  status.textContent='No phone fits. '+(culprits.length?'Ruled out by this answer'+(culprits.length>1?', any one of these':'')+': '+culprits.join('; ')+'.':'No single answer is the cause. Start over and pick fewer.');
}
form.addEventListener('change',update);
form.addEventListener('reset',function(){setTimeout(update,0);});
form.addEventListener('submit',function(e){e.preventDefault();});
form.hidden=false;
update();
})();
"""

QUESTIONS = [
    ("source", "Where do you want to buy it?", [("any", "Anywhere"), ("monthly", "From Verizon, monthly plan"), ("prepaid", "From Verizon, prepaid")]),
    ("keys", "What keys do you want?", [("any", "Either kind"), ("qwerty", "Full letter keyboard"), ("keypad", "Number keypad")]),
    ("flip", "Does it have to flip?", [("any", "No"), ("yes", "Yes, it has to flip")]),
    ("voice", "Do you want voice and text only?", [("any", "It does not matter"), ("only", "Only phones Verizon sells as Voice & Text Only")]),
    ("budget", "What is the most you will pay for the phone?", [("any", "No limit"), ("50", "$50"), ("100", "$100"), ("300", "$300"), ("400", "$400")]),
]

def long_date(iso):
    d = datetime.date.fromisoformat(iso[:10])
    return f"{d:%B} {d.day}, {d.year}"

def finder_phones(vz, kb, specs):
    """One record per phone, only from the snapshots. A missing key means we could not confirm it."""
    phones = []
    for p in kb["phones"]:
        phones.append({"name": p["name"], "kind": p["kind"], "maker": p["price_usd"], "status": p["status"],
                       "notes": p["notes"], "url": p["url"]})
    verizon = {}
    for p in vz["postpaid"]["phones"]:
        verizon[p["name"]] = {"name": p["name"], "monthly": p["retail_price"]}
    for p in vz["prepaid"]["phones"]:
        name = p["name"].removesuffix(" Prepaid")
        rec = verizon.setdefault(name, {"name": name})
        rec["prepaid"] = p["price"]
        if "note" in p:
            rec["notes"] = "Prepaid: " + p["note"]
    for spec in specs["phones"]:
        rec = verizon[spec["name"]]
        rec["spec"] = spec
        if spec["price"]["value"] is not None:
            rec["maker"] = spec["price"]["value"]
    phones += verizon.values()
    def lowest(p):
        found = [p[k] for k in ("maker", "monthly", "prepaid") if p.get(k) is not None]
        return (not found, min(found, default=0), p["name"])
    return sorted(phones, key=lowest)

def finder_card(p, vz, maker_date, vz_date, spec_date):
    esc = html.escape
    kind, spec = p.get("kind"), p.get("spec")
    if spec:
        maker_date = spec_date
    data = {"maker-date": maker_date, "vz-date": vz_date}
    for k in ("maker", "monthly", "prepaid"):
        if p.get(k) is not None:
            data[k] = f"{p[k]:.2f}"
    if kind:
        data["keys"] = "qwerty" if kind.endswith("_qwerty") else "keypad"
        data["flip"] = "yes" if kind.startswith("flip_") else "no"
    else:
        if spec["keys"]["value"] is not None:
            data["keys"] = {"keypad": "keypad", "letter keyboard": "qwerty", "none": "none"}[spec["keys"]["value"]]
        if spec["flip"]["value"] is not None:
            data["flip"] = "yes" if spec["flip"]["value"] else "no"
    if "Voice & Text Only" in p["name"]:
        data["voice"] = "yes"
    attrs = "".join(f' data-{k}="{esc(v)}"' for k, v in data.items())
    def source(url, label):
        return f'<a href="{esc(url)}">{esc(label)}<span class="sr"> for {esc(p["name"])}</span></a>'
    lines = []
    if kind:
        price = "not stated by the maker" if p["maker"] is None else f"${p['maker']:.2f}"
        keys = {"flip_qwerty": "Full letter keyboard", "bar_qwerty": "Full letter keyboard", "flip_keypad": "Number keypad"}[kind]
        lines.append(f"<p>Price: {price} (checked {maker_date}). {source(p['url'], 'Maker page')}</p>")
        lines.append(f"<p>Keys: {keys}. Flips: {'yes' if kind.startswith('flip_') else 'no'}.</p>")
        lines.append(f"<p>Status: {esc(p['status'])}.</p><p>{esc(p['notes'])}.</p>")
    else:
        for key, page_key, label in (("monthly", "postpaid", "Verizon, monthly plan"), ("prepaid", "prepaid", "Verizon, prepaid")):
            if key in p:
                lines.append(f"<p>{label}: ${p[key]:.2f} (checked {vz_date}). {source(vz[page_key]['url'], 'Verizon page')}</p>")
        if "maker" in p:
            lines.append(f"<p>Maker price: ${p['maker']:.2f} (checked {spec_date}). {source(spec['price']['source_url'], spec['price']['source_label'])}</p>")
        for field, label, words in (("keys", "Keys", {"keypad": "number keypad", "letter keyboard": "letter keyboard", "none": "no typing keys"}),
                                    ("flip", "Flips", {True: "yes", False: "no"}),
                                    ("browser", "Web browser", {True: "yes", False: "no"})):
            fact = spec[field]
            if fact["value"] is None:
                lines.append(f"<p>{label}: we couldn't confirm it.</p>")
            else:
                lines.append(f"<p>{label}: {words[fact['value']]}. {source(fact['source_url'], fact['source_label'])}</p>")
        if "note" in spec["browser"]:
            lines.append(f"<p><b>{esc(spec['browser']['note'])}</b></p>")
        if "notes" in p:
            lines.append(f"<p>{esc(p['notes'])}.</p>")
    return f'<li{attrs}><h3>{esc(p["name"])}</h3>{"".join(lines)}<p class="why" hidden></p></li>'

def finder_body(vz, kb, specs, stock_line):
    maker_date, vz_date, spec_date = (long_date(d["pulled_at"]) for d in (kb, vz, specs))
    phones = finder_phones(vz, kb, specs)
    cards = "".join(finder_card(p, vz, maker_date, vz_date, spec_date) for p in phones)
    fields = "".join(
        f"<fieldset><legend>{html.escape(q)}</legend>" + "".join(
            f'<label><input type="radio" name="{name}" value="{v}"{" checked" if v == "any" else ""}> {html.escape(t)}</label>'
            for v, t in opts) + "</fieldset>"
        for name, q, opts in QUESTIONS)
    return f"""<div class="finder"><h1>Phone finder</h1>
<p class="dek">Five questions, {len(phones)} phones. Each answer is checked against maker pages, user manuals and Verizon's pages.</p>
<p class="note">This is not every phone on sale, and we have not tested these. Verizon prices were checked {vz_date}. Maker pages and manuals were read {maker_date} and {spec_date}. Prices are for the phone, not the service plan. A phone we did not see on Verizon's pages may still work on Verizon. We couldn't confirm that. {stock_line}</p>
<noscript><p class="callout">The questions need JavaScript. Every phone is listed below.</p></noscript>
<form id="finder" hidden autocomplete="off">{fields}<button type="reset">Start over</button></form>
<p id="status" role="status"></p>
<h2 id="fit-head" hidden>Phones that fit</h2><ul class="phones" id="fit"></ul>
<h2 id="might-head" hidden>Might fit, but we couldn't confirm it</h2><ul class="phones" id="might"></ul>
<h2 id="all-head">All {len(phones)} phones, lowest price first</h2><ul class="phones" id="all">{cards}</ul>
</div>
<script>{FINDER_JS}</script>"""

def page(slug, title, desc, body):
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | {SITE}</title><meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="style.css"></head><body>
<header><a href="index.html">{SITE}</a><nav><a href="phone-finder.html">Finder</a><a href="verizon-flip-phones.html">Verizon</a><a href="flip-phones-with-keyboard.html">Keyboard</a><a href="phone-without-internet.html">No internet</a><a href="how-we-work.html">How we work</a></nav></header>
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
    specs = json.loads((ROOT / "data" / "verizon_specs_2026-12-30.json").read_text(encoding="utf-8"))
    checks = json.loads((ROOT / "data" / "page_checks_2026-12-30.json").read_text(encoding="utf-8"))
    spec = {p["name"]: p for p in specs["phones"]}
    def flips(p):
        return spec[p["name"].removesuffix(" Prepaid")]["flip"]["value"] is True
    post_flips = [p for p in post["phones"] if flips(p)]
    pre_flips = [p for p in pre["phones"] if flips(p)]
    today = long_date(checks["checked_at"])
    stock = checks["prepaid_stock"]
    assert len(stock["out_of_stock"]) == stock["phones_listed"], "not every prepaid phone is out of stock; rewrite the stock line"
    stock_line = (f"On {today}, <a href=\"{stock['source_url']}\">Verizon's prepaid list</a>, read without a location or sign-in, "
                  f"showed the one color listed for each of its {stock['phones_listed']} basic phones as out of stock.")
    def name_of(p):
        return p["name"].removesuffix(" Prepaid")
    voice_browser = spec["TCL FLIP 3 Voice & Text Only"]["browser"]
    voice_unsure = spec["TCL FLIP Pro Voice & Text Only"]["browser"]
    assert voice_browser["value"] is True and voice_unsure["value"] is None, "voice and text browser facts changed; rewrite the pages"

    rated = sorted([p for p in post["phones"] if p["reviews"] >= 100], key=lambda p: -p["rating"])
    best, worst = rated[0], rated[-1]
    by_rating = sorted([p for p in post_flips if p["rating"] is not None], key=lambda p: -p["rating"])
    top2 = {p["retail_price"] for p in by_rating[:2]}
    assert len(top2) == 1, "top two phones no longer share a price; rewrite the dek"
    top2_price = top2.pop()
    worst3_max = max(p["retail_price"] for p in by_rating[-3:])
    rows = "".join(
        f"<tr><td>{html.escape(p['name'])}</td><td class='num'>${p['retail_price']:.2f}</td>"
        f"<td class='num'>{stars(p['rating'])}</td><td class='num'>{p['reviews']:,}</td></tr>"
        for p in sorted(post_flips, key=lambda p: -(p["rating"] or 0)))
    pre_rows = "".join(
        f"<tr><td>{html.escape(p['name'].replace(' Prepaid',''))}</td><td class='num'>${p['price']:.2f}</td></tr>"
        for p in sorted(pre_flips, key=lambda p: p["price"]))
    voice_only = [p["name"] for p in post["phones"] if "Voice & Text Only" in p["name"]]

    other_rows = ""
    for plan, items, field in (("Monthly plan", post["phones"], "retail_price"), ("Prepaid", pre["phones"], "price")):
        for p in items:
            if flips(p):
                continue
            fact = spec[name_of(p)]["flip"]
            why = {"Light Phone II (Unlocked)": "Flat phone with no keys", "Orbic JOY 2": "Touch screen phone, no hinge"}[name_of(p)]
            other_rows += (f"<tr><td>{html.escape(name_of(p))}</td><td>{plan}</td><td class='num'>${p[field]:.2f}</td>"
                           f"<td><a href=\"{html.escape(fact['source_url'])}\">{why}</a></td></tr>")

    page("verizon-flip-phones", "Flip phones on Verizon, ranked by Verizon's own customers",
         "Verizon's flip phones with price and the star rating its customers gave them, plus the basic phones that do not flip.",
         f"""<h1>Flip phones on Verizon, ranked by Verizon's own customers</h1>
<p class="dek">Verizon lists {len(post['phones'])} basic phones on monthly plans, and {len(post_flips)} of them are flip phones. The two its customers rate best cost ${top2_price:.2f}. The three they rate worst cost ${worst3_max:.2f} or less.</p>
<div class="callout">Among phones with at least 100 reviews on Verizon's site, the
<b>{html.escape(best['name'])}</b> rates highest at {stars(best['rating'])} ({best['reviews']:,} reviews). The
<b>{html.escape(worst['name'])}</b> rates lowest at {stars(worst['rating'])} ({worst['reviews']:,} reviews), and it costs
${worst['retail_price']:.2f}, ${best['retail_price'] - worst['retail_price']:.2f} less.</div>
<h2>Flip phones on Verizon (monthly plans)</h2>
<div class="wrap"><table><tr><th>Phone</th><th>Retail price</th><th>Customer rating</th><th>Reviews</th></tr>{rows}</table></div>
<p class="note">Source: <a href="{post['url']}">Verizon basic phones</a>, checked {checked}. Ratings are Verizon customer reviews, not our testing.</p>
<h2>Prepaid flip phones on Verizon</h2>
<div class="wrap"><table><tr><th>Phone</th><th>Price</th></tr>{pre_rows}</table></div>
<p class="note">Source: <a href="{pre['url']}">Verizon Prepaid basic phones</a>, checked {checked}. Some colors were out of stock that day. {stock_line}</p>
<h2>Basic phones on Verizon that are not flip phones</h2>
<div class="wrap"><table><tr><th>Phone</th><th>Sold on</th><th>Price</th><th>Why it is not a flip</th></tr>{other_rows}</table></div>
<p class="note">Prices checked {checked}. We checked what kind of phone each one is on {today}; follow the link in the last column.</p>
<h2>If you want voice and text only</h2>
<p>Verizon sells two phones as voice and text only: {', '.join(html.escape(v) for v in voice_only)}.
That label does not prove a phone has no web browser. TCL's guide for the FLIP 3 version <a href="{html.escape(voice_browser['source_url'])}">describes one</a>.
See <a href="phone-without-internet.html">phones without internet</a>.</p>""")

    def voice_table(name):
        p = next(p for p in post["phones"] if p["name"] == name)
        return (f'<div class="wrap"><table><tr><th>Phone</th><th>Retail price</th><th>Customer rating</th></tr>'
                f"<tr><td>{html.escape(p['name'])}</td><td class='num'>${p['retail_price']:.2f}</td>"
                f"<td class='num'>{stars(p['rating'])} ({p['reviews']:,} reviews)</td></tr></table></div>")
    codes = checks["sign_in_codes"]
    page("phone-without-internet", "Phones without internet: what we could and could not confirm",
         "Verizon sells two phones as voice and text only. What that label does and does not tell you, and what they cost.",
         f"""<h1>Phones without internet: what we could and could not confirm</h1>
<p class="dek">Verizon sells two phones as voice and text only. We could not confirm that either has no web browser, and for one of them the maker's guide describes one.</p>
<h2>Sold as voice and text only, browser not confirmed</h2>
{voice_table("TCL FLIP Pro Voice & Text Only")}
<p>We could not confirm from Verizon or TCL whether this model has a web browser. If you need a phone with none, ask Verizon before you buy.</p>
<h2>Sold as voice and text only, but the guide describes a browser</h2>
{voice_table("TCL FLIP 3 Voice & Text Only")}
<p>TCL's <a href="{html.escape(voice_browser['source_url'])}">user guide for this model (T435V)</a> says: "{html.escape(voice_browser['quote'])}" Do not count on this phone to have no internet unless Verizon confirms it.</p>
<p class="note">Prices and ratings: <a href="{post['url']}">Verizon basic phones</a>, checked {checked}. Guide and browser facts checked {today}.</p>
<h2>Before you switch</h2>
<p>Check three things: that the phone works on your carrier's network, whether your plan changes when you move off a smartphone, and how sign-in codes for your bank and email will reach you.</p>
<p>Google says its sign-in codes <a href="{html.escape(codes['text_or_call']['source_url'])}">can be sent in a text message or a voice call</a>. Its <a href="{html.escape(codes['authenticator']['source_url'])}">Authenticator app</a> has Android and iOS versions, so do not assume a basic phone can run it. Ask your bank what it offers.</p>
<p class="note">Google help pages checked {today}.</p>""")

    kb_snapshot = json.loads((ROOT / "data" / "keyboard_phones_2026-12-28.json").read_text(encoding="utf-8"))
    kb = kb_snapshot["phones"]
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

    page("phone-finder", "Phone finder: flip phones and basic phones that fit your answers",
         "Answer five questions and see which phones fit, with dated prices and a link to each source.",
         finder_body(vz, kb_snapshot, specs, stock_line))

    page("how-we-work", "How we work", "Where our facts come from and how we test phones.",
         f"""<h1>How we work</h1>
<p>Every price, rating and compatibility claim on this site links to the page it came from, with the date we checked it.</p>
<p>When a page names a "best" phone, it's because we bought that phone and used it. So far we have not tested any phone by hand. Customer ratings we quote are the seller's reviews, labeled that way.</p>""")

    page("index", "Flip phones and dumbphones, checked against the source",
         "A buyer's guide to flip phones and dumbphones that cites every fact.",
         f"""<h1>Flip phones and dumbphones, checked against the source</h1>
<p class="dek">Every claim here links to where it came from and the date we checked.</p>
<h2>Start here</h2>
<p><a href="phone-finder.html">Phone finder: answer five questions, see which phones fit</a></p>
<p><a href="verizon-flip-phones.html">Flip phones on Verizon, ranked by Verizon's own customers</a>. The
{html.escape(best['name'])} leads at {stars(best['rating'])}; the {html.escape(worst['name'])} trails at {stars(worst['rating'])}
(among phones with at least 100 reviews on <a href="{post['url']}">Verizon's basic phones page</a>, checked {checked} and again {today}).</p>
<p><a href="flip-phones-with-keyboard.html">Flip phones with a keyboard: what you can actually buy</a></p>
<p><a href="phone-without-internet.html">Phones without internet: what we could and could not confirm</a></p>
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
