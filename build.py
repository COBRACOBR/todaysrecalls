"""Build the static recall site from data/ into site/.

Usage: python gen/build.py [--base https://todaysrecalls.com] [--adsense ca-pub-XXXX]
Data is US government public-domain data (NHTSA, FDA openFDA, CPSC).
"""
import csv, collections, datetime, html, io, json, os, pathlib, re, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent
if ROOT.name == "gen":
    ROOT = ROOT.parent
DATA, OUT = ROOT / "data", ROOT / "site"
args = sys.argv[1:]
BASE = (args[args.index("--base") + 1] if "--base" in args else "https://todaysrecalls.com").rstrip("/")
ADSENSE = args[args.index("--adsense") + 1] if "--adsense" in args else ""
# PREFIX: sub-path when hosted at e.g. user.github.io/todaysrecalls (empty on the real domain)
PREFIX = "/" + BASE.split("//", 1)[-1].split("/", 1)[1].strip("/") if BASE.count("/") > 2 else ""
# --noindex: temporary URL, keep search engines out until the real domain is connected
NOINDEX_ALL = "--noindex" in args
SITE = "Today's Recalls"
_g = {}
exec(pathlib.Path(__file__).resolve().with_name("guides.py").read_text(encoding="utf-8"), _g)
GUIDES = _g["GUIDES"]
TODAY = datetime.date.today()
NOW_TXT = TODAY.strftime("%B %-d, %Y") if os.name != "nt" else TODAY.strftime("%B %#d, %Y")

CAR_MAKES = ["ACURA", "ALFA ROMEO", "AUDI", "BMW", "BUICK", "CADILLAC", "CHEVROLET", "CHRYSLER", "DODGE",
             "FIAT", "FORD", "GENESIS", "GMC", "HONDA", "HYUNDAI", "INFINITI", "JAGUAR", "JEEP", "KIA",
             "LAND ROVER", "LEXUS", "LINCOLN", "LUCID", "MAZDA", "MERCEDES-BENZ", "MINI", "MITSUBISHI",
             "NISSAN", "POLESTAR", "PORSCHE", "RAM", "RIVIAN", "SCION", "SMART", "SUBARU", "TESLA", "TOYOTA",
             "VOLKSWAGEN", "VOLVO"]
SPECIAL_CASE = {"BMW": "BMW", "GMC": "GMC", "MINI": "MINI", "RAM": "RAM", "FIAT": "FIAT", "MERCEDES-BENZ": "Mercedes-Benz"}

e = lambda s: html.escape(str(s or ""), quote=True)


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return s or "x"


def nice(s):
    s = str(s or "").strip()
    if s in SPECIAL_CASE:
        return SPECIAL_CASE[s]
    words = {"FE", "VAN", "CAB", "AND", "THE", "NEW", "ONE", "AIR", "MAX", "BUS", "CAR", "SEL", "BAR"}

    def part(p):
        if not p:
            return p
        if any(c.isdigit() for c in p) or (len(p) <= 3 and p.isalpha() and p.upper() not in words):
            return p.upper()
        return p.capitalize()

    return " ".join("-".join(part(p) for p in w.split("-")) for w in s.split(" "))


def sentence(s):
    """Turn ALL-CAPS gov text into normal sentence case; keep normal text as is."""
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    if s and sum(c.isupper() for c in s) > 0.6 * max(1, sum(c.isalpha() for c in s)):
        s = s.lower()
        s = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), s)
    return s


def d8(s):
    try:
        return datetime.datetime.strptime(str(s)[:8], "%Y%m%d").date()
    except Exception:
        return None


def fmt(d):
    return d.strftime("%b %d, %Y") if d else "Unknown"


# ---------------------------------------------------------------- page shell
CSS = """:root{--ink:#14202e;--mut:#5a6779;--line:#e2e8f0;--bg:#f4f6fa;--card:#fff;--acc:#d32f2f;--acc2:#1452cc;--ok:#2e7d32;--navy:#0f1b2d}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;font:16.5px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}
a{color:var(--acc2);text-decoration:none}a:hover{text-decoration:underline}
header{background:var(--navy);color:#fff;position:sticky;top:0;z-index:10;box-shadow:0 2px 10px rgba(0,0,0,.15)}
.bar{max-width:1080px;margin:auto;padding:10px 16px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:9px;font-weight:800;font-size:20px;color:#fff;letter-spacing:-.2px}.logo:hover{text-decoration:none}.logo span{color:#ff6b6b}
.logo svg{width:30px;height:30px;flex:none}
nav{display:flex;gap:4px;flex-wrap:wrap}nav a{color:#c9d4e5;font-weight:600;font-size:15px;padding:6px 10px;border-radius:8px}nav a:hover{background:rgba(255,255,255,.08);color:#fff;text-decoration:none}
main{max-width:1080px;margin:auto;padding:18px 16px 44px}
h1{font-size:30px;line-height:1.22;margin:10px 0 8px;letter-spacing:-.3px}h2{font-size:21px;margin:30px 0 12px}
.lead{color:var(--mut);margin:0 0 18px;font-size:17px}.crumb{font-size:13.5px;color:var(--mut)}.crumb a{color:var(--mut)}
.hero{background:linear-gradient(135deg,#0f1b2d,#1d3557);color:#fff;border-radius:18px;padding:28px 24px;margin:6px 0 22px}
.hero h1{color:#fff;font-size:32px;margin-top:0}.hero .lead{color:#c9d4e5}
.finder{display:grid;grid-template-columns:1fr 1fr 1fr auto;gap:10px;margin-top:6px}
.finder select,.finder button{font:inherit;padding:12px 12px;border-radius:10px;border:1px solid #c9d4e5;background:#fff;color:var(--ink);min-width:0}
.finder button{background:var(--acc);color:#fff;border:0;font-weight:800;cursor:pointer;padding:12px 22px}.finder button:disabled{opacity:.5;cursor:default}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:12px 0;box-shadow:0 1px 2px rgba(16,24,40,.04)}
.card h3{margin:0 0 6px;font-size:18px;line-height:1.35}.meta{font-size:14px;color:var(--mut)}
.tag{display:inline-block;font-size:12.5px;font-weight:700;padding:2px 9px;border-radius:999px;background:#eef2f7;color:#34465c;margin:0 6px 6px 0}
.tag.red{background:#fdecea;color:var(--acc)}.tag.green{background:#e8f5e9;color:var(--ok)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px}.grid a{background:#fff;border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-weight:600;color:var(--ink)}
.grid a:hover{border-color:var(--acc2);color:var(--acc2);text-decoration:none}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:4px 0 8px}.tiles a{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px;color:var(--ink);font-weight:800;font-size:18px}
.tiles a span{display:block;font-weight:500;font-size:14px;color:var(--mut);margin-top:4px}.tiles a:hover{border-color:var(--acc2);text-decoration:none}
.stats{display:flex;gap:10px;flex-wrap:wrap}.stat{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 16px;min-width:140px}.stat b{display:block;font-size:24px}
.note{background:#fff8e1;border:1px solid #ffe082;border-radius:14px;padding:12px 16px;margin:14px 0}
dl{margin:0}dt{font-weight:700;margin-top:10px}dd{margin:2px 0 0}
table th,table td{padding:7px 8px;border-bottom:1px solid var(--line)}
.ad{margin:20px 0;min-height:90px}
footer{background:var(--navy);color:#9fb0c7;font-size:14px}footer .bar{display:block;padding:22px 16px}footer a{color:#dbe5f3}footer b{color:#fff}
.pager a{display:inline-block;margin:4px 6px 0 0;padding:4px 10px;border:1px solid var(--line);border-radius:8px;background:#fff}
@media(max-width:700px){h1,.hero h1{font-size:25px}.finder{grid-template-columns:1fr}.tiles{grid-template-columns:1fr}.hero{padding:20px 16px}}"""


def page(path, title, desc, body, crumbs=None, ld=None, noindex=False, lastmod=None):
    url = BASE + path
    head_ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(ADSENSE)}" crossorigin="anonymous"></script>' if ADSENSE else "")
    crumb_html = ""
    if crumbs:
        crumb_html = '<div class="crumb">' + " › ".join(f'<a href="{e(u)}">{e(t)}</a>' if u else e(t) for t, u in crumbs) + "</div>"
        bl = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, **({"item": BASE + u} if u else {})} for i, (t, u) in enumerate(crumbs)]}
        ld = (ld or []) + [bl]
    ld_html = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc[:300])}"><link rel="canonical" href="{e(url)}">
{'<meta name="robots" content="noindex">' if (noindex or NOINDEX_ALL) else ''}<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc[:300])}"><meta property="og:url" content="{e(url)}"><meta property="og:type" content="website">
<style>{CSS}</style>{head_ads}{ld_html}</head><body>
<header><div class="bar"><a class="logo" href="/"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 2 4 7v8c0 7.3 5.1 13.6 12 15 6.9-1.4 12-7.7 12-15V7L16 2z" fill="#d32f2f"/><path d="M14.5 9h3v9h-3zm0 11h3v3h-3z" fill="#fff"/></svg>Today's <span>Recalls</span></a><nav><a href="/this-week/">This week</a><a href="/cars/">Car recalls</a><a href="/food/">Food recalls</a><a href="/products/">Product recalls</a><a href="/guides/">Guides</a></nav></div></header>
<main>{crumb_html}{body}</main>
<footer><div class="bar"><p><b>{SITE}</b> organizes official U.S. recall notices from NHTSA, the FDA and the CPSC so they are easier to search. We are an independent site, not affiliated with any government agency or manufacturer. Always confirm with the official source linked on each page.</p>
<p><a href="/guides/">Guides</a> · <a href="/guides/how-we-make-this-site/">Our data</a> · <a href="/about/">About</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact</a></p></div></footer></body></html>"""
    f = OUT / path.lstrip("/") / "index.html" if path.endswith("/") else OUT / path.lstrip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    if PREFIX:
        doc = doc.replace('href="/', f'href="{PREFIX}/')
    f.write_text(doc, encoding="utf-8", newline="\n")
    if not noindex:
        SITEMAP.append((path, lastmod))


SITEMAP = []
ALL = {}


def faq_ld(qas):
    return [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}]


def faq_html(qas):
    return "<h2>Frequently asked questions</h2>" + "".join(f'<div class="card"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q, a in qas)


# ---------------------------------------------------------------- cars (NHTSA)

FINDER_DATA = {}


def finder_html():
    return ('<div class="finder" id="finder"><select id="fmk" aria-label="Make"><option value="">Make</option></select>'
            '<select id="fmd" aria-label="Model" disabled><option value="">Model</option></select>'
            '<select id="fyr" aria-label="Year" disabled><option value="">Year</option></select>'
            '<button id="fgo" disabled>Check</button></div>'
            '<script>(function(){var P="' + PREFIX + '",D,mk=document.getElementById("fmk"),md=document.getElementById("fmd"),yr=document.getElementById("fyr"),go=document.getElementById("fgo");'
            'function opt(sel,label,items){sel.innerHTML="<option value=\'\'>"+label+"</option>";items.forEach(function(i){var o=document.createElement("option");o.value=i[0];o.textContent=i[1];sel.appendChild(o)});sel.disabled=!items.length}'
            'fetch(P+"/assets/vehicles.json").then(function(r){return r.json()}).then(function(d){D=d;opt(mk,"Make",Object.keys(d).sort().map(function(k){return[k,d[k].n]}))});'
            'mk.onchange=function(){var m=D[mk.value];opt(md,"Model",m?Object.keys(m.m).sort().map(function(k){return[k,m.m[k].n]}):[]);opt(yr,"Year",[]);go.disabled=true};'
            'md.onchange=function(){var m=D[mk.value].m[md.value];opt(yr,"Year",m?Object.keys(m.y).sort().reverse().map(function(k){return[k,k]}):[]);go.disabled=true};'
            'yr.onchange=function(){go.disabled=!yr.value};'
            'go.onclick=function(){var b=P+"/cars/"+mk.value+"/"+md.value+"/",f=D[mk.value].m[md.value].y[yr.value];location.href=b+(yr.value?yr.value+"/"+(f==2?"problems/":""):"")};})();</script>')

def load_cars():
    csv.field_size_limit(10 ** 8)
    z = zipfile.ZipFile(DATA / "FLAT_RCL_POST_2010.zip")
    f = io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8", errors="replace", newline="")
    camps = {}
    by_vehicle = collections.defaultdict(set)  # (make, model, year) -> campnos
    for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
        if len(r) < 22 or r[10] != "V":
            continue
        make, model, year, camp = r[2].strip(), r[3].strip(), r[4].strip(), r[1].strip()
        if make not in CAR_MAKES or not (year.isdigit() and 2010 <= int(year) <= TODAY.year + 1):
            continue
        c = camps.setdefault(camp, {"camp": camp, "mfr": r[7].strip(), "date": d8(r[15]), "ndate": d8(r[12]),
                                    "units": r[11].strip(), "defect": sentence(r[19]), "conseq": sentence(r[20]),
                                    "remedy": sentence(r[21]), "notes": sentence(r[22]) if len(r) > 22 else "",
                                    "comps": set(), "vehicles": set(), "mfgcamp": r[5].strip(),
                                    "dnd": len(r) > 27 and r[27].strip().upper() == "YES",
                                    "park": len(r) > 28 and r[28].strip().upper() == "YES"})
        if r[6].strip():
            c["comps"].add(r[6].strip())
        c["vehicles"].add((make, model, year))
        by_vehicle[(make, model, year)].add(camp)
    return camps, by_vehicle


def comp_nice(c):
    return sentence(c.split(":")[0]).capitalize() if c else "Other"


def recall_card(c, link=True):
    flags = ""
    if c["dnd"]:
        flags += '<span class="tag red">Do not drive</span>'
    if c["park"]:
        flags += '<span class="tag red">Park outside</span>'
    comps = "".join(f'<span class="tag">{e(comp_nice(x))}</span>' for x in sorted({comp_nice(x) for x in c["comps"]}))
    title = f'<a href="/recall/{slug(c["camp"])}/">NHTSA recall {e(c["camp"])}</a>' if link else f'NHTSA recall {e(c["camp"])}'
    return f"""<div class="card"><h3>{title}</h3><div class="meta">Reported {fmt(c['date'])} · {e(c["mfr"])}</div>
<div>{flags}{comps}</div><p><b>Problem:</b> {e(c['defect'][:600])}{'…' if len(c['defect'])>600 else ''}</p>
<p><b>Risk:</b> {e(c['conseq'][:400])}{'…' if len(c['conseq'])>400 else ''}</p><p><b>Fix:</b> {e(c['remedy'][:400])}{'…' if len(c['remedy'])>400 else ''}</p></div>"""


CMPL_FILES = ["COMPLAINTS_RECEIVED_2010-2014.zip", "COMPLAINTS_RECEIVED_2015-2019.zip",
              "COMPLAINTS_RECEIVED_2020-2024.zip", "COMPLAINTS_RECEIVED_2025-2026.zip"]
MIN_COMPLAINTS = 5


def load_complaints():
    """Aggregate NHTSA owner complaints per (make, model, year). Never stores names, VINs or dealer data."""
    csv.field_size_limit(10 ** 8)
    agg = {}
    for name in CMPL_FILES:
        fp = DATA / name
        if not fp.exists():
            continue
        z = zipfile.ZipFile(fp)
        for member in z.namelist():
            f = io.TextIOWrapper(z.open(member), encoding="utf-8", errors="replace", newline="")
            for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if len(r) < 20:
                    continue
                mk, md, yr = r[3].strip(), r[4].strip(), r[5].strip()
                if mk not in CAR_MAKES or not (yr.isdigit() and 2010 <= int(yr) <= TODAY.year + 1):
                    continue
                a = agg.get((mk, md, yr))
                if a is None:
                    a = agg[(mk, md, yr)] = {"n": 0, "crash": 0, "fire": 0, "inj": 0, "dead": 0, "ids": {},
                                             "comps": collections.Counter(), "miles": collections.defaultdict(list), "samples": []}
                odi = r[1].strip()
                comp = comp_nice(r[11].strip()) if r[11].strip() else "Unknown or other"
                seen_comps = a["ids"].get(odi)
                if seen_comps is not None:
                    if comp not in seen_comps:
                        seen_comps.add(comp)
                        a["comps"][comp] += 1
                    continue
                a["ids"][odi] = {comp}
                a["n"] += 1
                a["crash"] += r[6] == "Y"
                a["fire"] += r[8] == "Y"
                a["inj"] += int(r[9]) if r[9].strip().isdigit() else 0
                a["dead"] += int(r[10]) if r[10].strip().isdigit() else 0
                comps = [comp]
                a["comps"][comp] += 1
                mi = r[17].strip()
                if mi.isdigit() and 0 < int(mi) < 500000 and len(a["miles"][comps[0]]) < 400:
                    a["miles"][comps[0]].append(int(mi))
                txt = r[19].strip()
                if len(txt) > 80:
                    smp = a["samples"]
                    smp.append((r[16], comps[0], txt[:900], mi))
                    if len(smp) > 12:
                        smp.sort(reverse=True)
                        del smp[6:]
    for a in agg.values():
        a.pop("ids", None)
        a["samples"].sort(reverse=True)
        a["samples"] = a["samples"][:6]
    return {k: v for k, v in agg.items() if v["n"] >= MIN_COMPLAINTS}


BW_MODELS = set()


def pick_bw_models(cmpl):
    """Models with enough history to compare years honestly."""
    per = collections.defaultdict(list)
    for (mk, md, yr), a in cmpl.items():
        per[(mk, md)].append((yr, a))
    for k, lst in per.items():
        old = [x for x in lst if int(x[0]) <= TODAY.year - 2]
        if len(old) >= 4 and sum(a["n"] for _, a in old) >= 60:
            BW_MODELS.add(k)
    return per


def severity(a):
    return a["crash"] * 5 + a["fire"] * 10 + a["inj"] * 5


def build_best_worst(per, by_vehicle):
    for (mk, md) in sorted(BW_MODELS):
        lst = sorted(per[(mk, md)], key=lambda x: x[0])
        judged = [(y, a) for y, a in lst if int(y) <= TODAY.year - 2]
        age = lambda y: max(1, TODAY.year - int(y) + 1)
        score = {y: (a["n"] + severity(a)) / age(y) for y, a in judged}
        ranked = sorted(judged, key=lambda x: score[x[0]])
        best, worst = ranked[:3], ranked[::-1][:3]
        name = f"{nice(mk)} {nice(md)}"
        top_issue = lambda a: next((c for c, _ in a["comps"].most_common() if c != "Unknown or other"), "Not specified")
        rows = "".join(
            f'<tr><td><a href="/cars/{slug(mk)}/{slug(md)}/{y}/problems/">{y}</a></td><td>{a["n"]:,}</td><td>{a["n"] / age(y):,.0f}</td><td>{a["crash"]:,}</td><td>{a["fire"]:,}</td><td>{a["inj"]:,}</td>'
            f'<td>{len(by_vehicle.get((mk, md, y), ())) }</td><td>{e(top_issue(a))}</td></tr>' for y, a in lst)
        card = lambda y, a, good: (f'<div class="card"><h3><a href="/cars/{slug(mk)}/{slug(md)}/{y}/problems/">{y} {e(name)}</a> '
                                   f'<span class="tag {"green" if good else "red"}">{"Fewer problems" if good else "More problems"}</span></h3>'
                                   f'<p>{a["n"]:,} complaints ({a["n"] / age(y):,.0f} per year on the road), {a["crash"]:,} crash{"es" if a["crash"] != 1 else ""}, {a["fire"]:,} fire{"s" if a["fire"] != 1 else ""} reported. Most common issue: {e(top_issue(a).lower())}.</p></div>')
        recent = [y for y, _ in lst if int(y) > TODAY.year - 2]
        qas = [(f"What is the best year for the {name}?", f"Based on NHTSA owner complaints, the {best[0][0]} {name} has the fewest reported problems among the years we compared ({best[0][1]['n']:,} complaints)."),
               (f"What year {name} should I avoid?", f"The {worst[0][0]} {name} has the most reported problems ({worst[0][1]['n']:,} complaints, {worst[0][1]['crash']:,} crashes). Top issue: {top_issue(worst[0][1]).lower()}."),
               ("How is this ranking made?", "We count owner complaints filed with NHTSA for each model year, give extra weight to crashes, fires and injuries, and divide by the number of years the car has been on the road so older and newer years compare fairly. The numbers are not adjusted for how many cars were sold.")]
        body = f"""<h1>{e(name)} Best and Worst Years</h1><p class="lead">Which {e(name)} years have the most and fewest problems? Ranked from {sum(a['n'] for _, a in lst):,} official NHTSA owner complaints across {len(lst)} model years.</p>
<h2>Years with the fewest problems</h2>{''.join(card(y, a, True) for y, a in best)}
<h2>Years to be careful with</h2>{''.join(card(y, a, False) for y, a in worst)}<div class="ad"></div>
<h2>All {e(name)} years compared</h2><div class="card" style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;font-size:15px"><tr style="text-align:left"><th>Year</th><th>Complaints</th><th>Per year on the road</th><th>Crashes</th><th>Fires</th><th>Injuries</th><th>Recalls</th><th>Top issue</th></tr>{rows}</table></div>
<div class="note">How to read this: more complaints can also mean more cars were sold. {('Years ' + ', '.join(recent) + ' are too new to judge fairly, so they are not ranked.') if recent else ''} Always check a used car's VIN for open recalls at <a href="https://www.nhtsa.gov/recalls" rel="nofollow noopener" target="_blank">nhtsa.gov/recalls</a> and get an inspection before buying.</div>
{faq_html(qas)}"""
        page(f"/cars/{slug(mk)}/{slug(md)}/best-worst-years/", f"{name} Best and Worst Years (by Owner Complaints)"[:70],
             f"The best and worst {name} years ranked by NHTSA owner complaints, crashes and fires. Years to buy and years to avoid.", body,
             crumbs=[("Home", "/"), ("Car recalls", "/cars/"), (nice(mk), f"/cars/{slug(mk)}/"), (nice(md), f"/cars/{slug(mk)}/{slug(md)}/"), ("Best & worst years", None)],
             ld=faq_ld(qas))


def build_problems(cmpl, by_vehicle, models):
    for (mk, md, yr), a in cmpl.items():
        nm = f"{yr} {nice(mk)} {nice(md)}"
        n = a["n"]
        top = a["comps"].most_common(10)
        mx = top[0][1] if top else 1
        bars = "".join(
            f'<div class="card" style="padding:10px 14px"><b>{e(c)}</b> <span class="meta">{v:,} complaint{"s" if v != 1 else ""}'
            + (f' · typical mileage {sorted(a["miles"][c])[len(a["miles"][c]) // 2]:,}' if a["miles"].get(c) else "")
            + f'</span><div style="height:8px;background:#eef2f7;border-radius:6px;margin-top:6px"><div style="height:8px;width:{max(3, int(100 * v / mx))}%;background:#c62828;border-radius:6px"></div></div></div>'
            for c, v in top)
        samples = "".join(
            f'<div class="card"><div class="meta">{e(comp)} · reported {fmt(d8(ld))}{f" · {int(mi):,} miles" if mi.isdigit() else ""}</div><p>{e(sentence(t))}{"…" if len(t) >= 900 else ""}</p></div>'
            for ld, comp, t, mi in a["samples"])
        has_recalls = (mk, md, yr) in by_vehicle
        nrec = len(by_vehicle.get((mk, md, yr), ()))
        worst = next((c for c, _ in top if c != "Unknown or other"), "not specified")
        qas = [(f"What are the most common problems with the {nm}?", f"Based on {n:,} complaints filed with NHTSA, the most reported problem areas are: " + ", ".join(c for c, _ in top[:3]) + "."),
               (f"Is the {nm} a reliable car?", f"Owners filed {n:,} complaints with NHTSA for the {nm}, including {a['crash']:,} that mention a crash and {a['fire']:,} that mention a fire. Compare with other model years below before buying."),
               (f"Does the {nm} have recalls?", f"Yes, {nrec} safety recall{'s' if nrec != 1 else ''}. See the recall list for free fixes." if nrec else f"No NHTSA safety recalls are listed for the {nm} at this time."),
               ("Where do these complaints come from?", "They are owner reports submitted to the U.S. National Highway Traffic Safety Administration (NHTSA). They are not verified by NHTSA and do not prove a defect, but many complaints about the same part can lead to an investigation or recall.")]
        oy = "".join(f'<a href="/cars/{slug(mk)}/{slug(md)}/{y}/problems/">{y} {e(nice(md))}</a>' for y in sorted(models[mk][md]) if y != yr and (mk, md, y) in cmpl)
        prev = cmpl.get((mk, md, str(int(yr) - 1)))
        yoy = ""
        if prev:
            diff = (n - prev["n"]) * 100 // max(1, prev["n"])
            word = "more" if diff > 0 else "fewer"
            yoy = (f'<p>Compared with the {int(yr)-1} model ({prev["n"]:,} complaints), the {e(nm)} has <b>{abs(diff)}% {word}</b> complaints.</p>' if diff
                   else f'<p>The {e(nm)} has about the same number of complaints as the {int(yr)-1} model.</p>')
        bw = f'<div class="note">Buying used? See the <a href="/cars/{slug(mk)}/{slug(md)}/best-worst-years/">best and worst {e(nice(mk))} {e(nice(md))} years</a>.</div>' if (mk, md) in BW_MODELS else ""

        body = f"""<h1>{e(nm)} Problems and Complaints</h1><p class="lead">{n:,} owner complaints filed with NHTSA for the {e(nm)}. The most reported problem is <b>{e(worst.lower())}</b>.</p>
<div class="stats"><div class="stat"><span class="meta">Complaints</span><b>{n:,}</b></div><div class="stat"><span class="meta">Crashes reported</span><b>{a['crash']:,}</b></div><div class="stat"><span class="meta">Fires reported</span><b>{a['fire']:,}</b></div><div class="stat"><span class="meta">Injuries</span><b>{a['inj']:,}</b></div><div class="stat"><span class="meta">Recalls</span><b>{nrec}</b></div></div>
{f'<div class="note">This vehicle has <b>{nrec} safety recall{"s" if nrec != 1 else ""}</b>. Repairs are free: <a href="/cars/{slug(mk)}/{slug(md)}/{yr}/">see the {e(nm)} recalls</a>.</div>' if has_recalls else ''}
{yoy}{bw}<h2>Most reported problems</h2>{bars}<div class="ad"></div>
<h2>Recent owner complaints</h2><p class="meta">Excerpts from complaints submitted to NHTSA. They are the owners' own words and are not verified.</p>{samples}
{faq_html(qas)}{f'<h2>Other {e(nice(mk))} {e(nice(md))} years</h2><div class="grid">{oy}</div>' if oy else ''}"""
        page(f"/cars/{slug(mk)}/{slug(md)}/{yr}/problems/", f"{nm} Problems: {n:,} Complaints – Top Issues"[:70],
             f"The most common {nm} problems from {n:,} NHTSA owner complaints: {', '.join(c.lower() for c, _ in top[:3])}. Crashes, fires and recalls.", body,
             crumbs=[("Home", "/"), ("Car recalls", "/cars/"), (nice(mk), f"/cars/{slug(mk)}/"), (nice(md), f"/cars/{slug(mk)}/{slug(md)}/"), (f"{yr} problems", None)],
             ld=faq_ld(qas), noindex=n < 10)


def build_cars():
    camps, by_vehicle = load_cars()
    cmpl = load_complaints()
    per_model = pick_bw_models(cmpl)
    models = collections.defaultdict(lambda: collections.defaultdict(set))  # make -> model -> years
    for (mk, md, yr) in list(by_vehicle) + list(cmpl):
        models[mk][md].add(yr)

    # recall detail pages
    for c in camps.values():
        vlist = sorted(c["vehicles"], key=lambda v: (v[0], v[1], v[2]))
        vh = "".join(f'<a href="/cars/{slug(m)}/{slug(md)}/{y}/">{y} {e(nice(m))} {e(nice(md))}</a>' for m, md, y in vlist[:300])
        name = ", ".join(sorted({f"{nice(m)} {nice(md)}" for m, md, _ in vlist}))[:120]
        yrs = sorted({y for _, _, y in vlist})
        yr_txt = yrs[0] if len(yrs) == 1 else f"{yrs[0]}-{yrs[-1]}"
        title = f"Recall {c['camp']}: {yr_txt} {name} – {comp_nice(next(iter(c['comps']), ''))}"
        units = f"{int(c['units']):,}" if c["units"].isdigit() else "Unknown"
        body = f"""<h1>{e(title)}</h1><p class="lead">Official NHTSA safety recall {e(c['camp'])}, reported {fmt(c['date'])}. Plain-language summary of the problem, the risk and the free fix.</p>
<div class="stats"><div class="stat"><span class="meta">Vehicles affected</span><b>{units}</b></div><div class="stat"><span class="meta">Report date</span><b>{fmt(c['date'])}</b></div><div class="stat"><span class="meta">Owner letters</span><b>{fmt(c['ndate'])}</b></div></div>
{'<div class="note"><b>Safety advisory:</b> NHTSA and the manufacturer advise owners <b>not to drive</b> the affected vehicles until the repair is done.</div>' if c['dnd'] else ''}
{'<div class="note"><b>Safety advisory:</b> owners are advised to <b>park outside and away from structures</b> until the repair is done because of a fire risk.</div>' if c['park'] else ''}
<div class="card"><dl><dt>What is wrong</dt><dd>{e(c['defect'])}</dd><dt>Why it matters</dt><dd>{e(c['conseq'])}</dd><dt>How it will be fixed</dt><dd>{e(c['remedy'])}</dd>
{f"<dt>Notes</dt><dd>{e(c['notes'])}</dd>" if c['notes'] else ''}<dt>Manufacturer campaign number</dt><dd>{e(c['mfgcamp'] or 'Not listed')}</dd></dl></div>
<div class="ad"></div>
<h2>Vehicles included in this recall</h2><div class="grid">{vh}</div>
<div class="note">Recall repairs are free at authorized dealers. To confirm whether <b>your</b> car is included, enter your 17-character VIN at the official <a href="https://www.nhtsa.gov/recalls" rel="nofollow noopener" target="_blank">NHTSA recall lookup</a>.</div>"""
        page(f"/recall/{slug(c['camp'])}/", title[:65] + (" | Today's Recalls" if len(title) < 46 else ""),
             f"{yr_txt} {name} recall {c['camp']}: {c['defect'][:200]}", body,
             crumbs=[("Home", "/"), ("Car recalls", "/cars/"), (f"Recall {c['camp']}", None)], lastmod=c["date"])

    # vehicle (make/model/year) pages
    for (mk, md, yr), cs in by_vehicle.items():
        lst = sorted((camps[x] for x in cs), key=lambda c: c["date"] or datetime.date.min, reverse=True)
        n = len(lst)
        comps = collections.Counter(comp_nice(x) for c in lst for x in c["comps"])
        dnd = sum(c["dnd"] for c in lst)
        nm = f"{yr} {nice(mk)} {nice(md)}"
        latest = lst[0]
        qas = [(f"How many recalls does the {nm} have?", f"There {'is' if n == 1 else 'are'} {n} NHTSA safety recall{'s' if n != 1 else ''} on record for the {nm}. The most recent was reported on {fmt(latest['date'])}."),
               (f"What is the most common recall problem on the {nm}?", f"The component mentioned most often is: {comps.most_common(1)[0][0] if comps else 'not specified'}."),
               ("Do I have to pay for a recall repair?", "No. Safety recall repairs are done free of charge by authorized dealers, even if the warranty has ended."),
               (f"How do I check if my {nm} has an open recall?", "Enter your vehicle's 17-character VIN in the official NHTSA recall lookup at nhtsa.gov/recalls, or ask any authorized dealer.")]
        other_years = sorted(y for y in models[mk][md] - {yr} if (mk, md, y) in by_vehicle)
        oy = "".join(f'<a href="/cars/{slug(mk)}/{slug(md)}/{y}/">{y} {e(nice(md))}</a>' for y in other_years)
        ca = cmpl.get((mk, md, yr))
        cbox = (f'<div class="note">Owners also filed <b>{ca["n"]:,} complaints</b> about the {e(nm)}. Top issue: {e(ca["comps"].most_common(1)[0][0].lower())}. <a href="/cars/{slug(mk)}/{slug(md)}/{yr}/problems/">See all {e(nm)} problems</a>.</div>' if ca else "")
        body = f"""<h1>{e(nm)} Recalls</h1><p class="lead">{n} official safety recall{'s' if n != 1 else ''} for the {e(nm)}, from official NHTSA data.</p>
<div class="stats"><div class="stat"><span class="meta">Total recalls</span><b>{n}</b></div><div class="stat"><span class="meta">Latest recall</span><b>{fmt(latest['date'])}</b></div><div class="stat"><span class="meta">"Do not drive" warnings</span><b>{dnd}</b></div></div>
{'<div class="note"><b>Important:</b> at least one recall for this vehicle carries a <b>do not drive</b> warning. Check your VIN now.</div>' if dnd else ''}
{cbox}<h2>Most affected parts</h2><div>{''.join(f'<span class="tag">{e(k)} ({v})</span>' for k, v in comps.most_common(8))}</div>
<div class="ad"></div><h2>All recalls for the {e(nm)}</h2>{''.join(recall_card(c) for c in lst)}
<div class="note">Check your own car: enter your VIN at the official <a href="https://www.nhtsa.gov/recalls" rel="nofollow noopener" target="_blank">NHTSA recall lookup</a>. Repairs are free. <a href="/guides/check-car-recall-by-vin/">Step-by-step guide</a>.</div>
{faq_html(qas)}{f'<h2>Other {e(nice(mk))} {e(nice(md))} model years</h2><div class="grid">{oy}</div>' if oy else ''}"""
        page(f"/cars/{slug(mk)}/{slug(md)}/{yr}/", f"{nm} Recalls ({n}) – Problems & Free Fixes",
             f"All {n} safety recalls for the {nm}: what is wrong, the risk, and how it is fixed for free.", body,
             crumbs=[("Home", "/"), ("Car recalls", "/cars/"), (nice(mk), f"/cars/{slug(mk)}/"), (nice(md), f"/cars/{slug(mk)}/{slug(md)}/"), (yr, None)],
             ld=faq_ld(qas), noindex=not (n >= 3 or ca), lastmod=latest["date"])

    # model pages
    for mk, mds in models.items():
        for md, yrs in mds.items():
            rows = []
            for y in sorted(yrs, reverse=True):
                cnt = len(by_vehicle.get((mk, md, y), ()))
                cc = cmpl[(mk, md, y)]["n"] if (mk, md, y) in cmpl else 0
                parts = []
                if cnt:
                    parts.append(f'<a href="/cars/{slug(mk)}/{slug(md)}/{y}/">{cnt} recall{"s" if cnt != 1 else ""}</a>')
                if cc:
                    parts.append(f'<a href="/cars/{slug(mk)}/{slug(md)}/{y}/problems/">{cc:,} complaint{"s" if cc != 1 else ""}</a>')
                rows.append(f'<div class="card" style="margin:0;padding:10px 12px"><b>{y}</b><br>{" · ".join(parts)}</div>')
            tot = len(set().union(*(by_vehicle.get((mk, md, y), set()) for y in yrs)))
            totc = sum(cmpl[(mk, md, y)]["n"] for y in yrs if (mk, md, y) in cmpl)
            bwl = f'<div class="note">Not sure which year to buy? See the <a href="/cars/{slug(mk)}/{slug(md)}/best-worst-years/">best and worst {e(nice(mk))} {e(nice(md))} years</a>.</div>' if (mk, md) in BW_MODELS else ""
            body = f"""<h1>{e(nice(mk))} {e(nice(md))} Recalls and Problems by Year</h1><p class="lead">{tot} NHTSA safety recalls and {totc:,} owner complaints across {len(yrs)} model years. Pick your year.</p>{bwl}<div class="grid">{''.join(rows)}</div>"""
            page(f"/cars/{slug(mk)}/{slug(md)}/", f"{nice(mk)} {nice(md)} Recalls & Problems by Year",
                 f"Every {nice(mk)} {nice(md)} safety recall and owner complaint by model year, from official NHTSA data.", body,
                 crumbs=[("Home", "/"), ("Car recalls", "/cars/"), (nice(mk), f"/cars/{slug(mk)}/"), (nice(md), None)])
        # make page
        items = sorted(mds.items(), key=lambda kv: kv[0])
        grid = "".join(f'<a href="/cars/{slug(mk)}/{slug(md)}/">{e(nice(md))}</a>' for md, _ in items)
        recent = sorted({c for (m, _, _), cs in by_vehicle.items() if m == mk for c in cs}, key=lambda x: camps[x]["date"] or datetime.date.min, reverse=True)[:5]
        body = f"""<h1>{e(nice(mk))} Recalls</h1><p class="lead">Safety recalls for {len(items)} {e(nice(mk))} models since 2010, from official NHTSA data.</p>
<h2>Choose your model</h2><div class="grid">{grid}</div><div class="ad"></div><h2>Latest {e(nice(mk))} recalls</h2>{''.join(recall_card(camps[c]) for c in recent)}"""
        page(f"/cars/{slug(mk)}/", f"{nice(mk)} Recalls – All Models & Years", f"All {nice(mk)} safety recalls by model and year, with plain-language summaries.", body,
             crumbs=[("Home", "/"), ("Car recalls", "/cars/"), (nice(mk), None)])

    build_problems(cmpl, by_vehicle, models)
    build_best_worst(per_model, by_vehicle)
    build_rankings(camps)
    ALL["camps"] = camps
    for mk, mds in models.items():
        ent = FINDER_DATA.setdefault(slug(mk), {"n": nice(mk), "m": {}})
        for md, yrs in mds.items():
            ys = {}
            for y in yrs:
                has_r, has_c = (mk, md, y) in by_vehicle, (mk, md, y) in cmpl
                if has_r or has_c:
                    ys[y] = 1 if has_r else 2
            if ys:
                ent["m"][slug(md)] = {"n": nice(md), "y": ys}
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "vehicles.json").write_text(json.dumps(FINDER_DATA, separators=(",", ":")), encoding="utf-8")
    grid = "".join(f'<a href="/cars/{slug(m)}/">{e(nice(m))}</a>' for m in sorted(models))
    latest = sorted(camps.values(), key=lambda c: c["date"] or datetime.date.min, reverse=True)
    body = f"""<div class="hero"><h1>Car Recalls and Problems by Make, Model and Year</h1><p class="lead">Search {len(camps):,} official NHTSA recalls and owner complaints since 2010. Updated {NOW_TXT}.</p>{finder_html()}</div>
<div class="note">Which brands had the most recalls this year? See the <a href="/cars/most-recalled/">most recalled cars of {TODAY.year}</a>.</div>
<h2>Choose your make</h2><div class="grid">{grid}</div><div class="ad"></div><h2>Newest car recalls</h2>{''.join(recall_card(c) for c in latest[:15])}"""
    page("/cars/", "Car Recalls by Make, Model & Year | Today's Recalls", "Look up every car recall by make, model and year. Official NHTSA data in plain English, updated daily.", body,
         crumbs=[("Home", "/"), ("Car recalls", None)])
    return latest[:8], len(camps)


# ---------------------------------------------------------------- rankings + this week (shareable data pages)
RANK_FIRST_YEAR = 2015


def units_of(c):
    return int(c["units"]) if c["units"].isdigit() else 0


def build_rankings(camps):
    years = list(range(TODAY.year, RANK_FIRST_YEAR - 1, -1))
    for y in years:
        cs = [c for c in camps.values() if c["date"] and c["date"].year == y]
        if not cs:
            continue
        brands, models = collections.Counter(), collections.Counter()
        for c in cs:
            mks = {m for m, _, _ in c["vehicles"]}
            for m in mks:
                brands[m] += 1
            for m, md in {(m, md) for m, md, _ in c["vehicles"]}:
                models[(m, md)] += 1
        so_far = y == TODAY.year
        label = f"{y} (so far)" if so_far else str(y)
        tot_units = sum(units_of(c) for c in cs)
        dnd = [c for c in cs if c["dnd"] or c["park"]]
        big = sorted(cs, key=units_of, reverse=True)[:15]
        brow = "".join(f'<tr><td>{i}</td><td><a href="/cars/{slug(m)}/">{e(nice(m))}</a></td><td>{n}</td></tr>'
                       for i, (m, n) in enumerate(brands.most_common(25), 1))
        mrow = "".join(f'<tr><td>{i}</td><td><a href="/cars/{slug(m)}/{slug(md)}/">{e(nice(m))} {e(nice(md))}</a></td><td>{n}</td></tr>'
                       for i, ((m, md), n) in enumerate(models.most_common(25), 1))
        grow = "".join(f'<tr><td><a href="/recall/{slug(c["camp"])}/">{e(c["camp"])}</a></td><td>{e(c["mfr"])}</td><td>{units_of(c):,}</td><td>{e(comp_nice(next(iter(sorted(c["comps"])), "")))}</td></tr>' for c in big)
        top_b = brands.most_common(1)[0]
        top_m = models.most_common(1)[0]
        other = "".join(f'<a href="/cars/most-recalled/{"" if yy == TODAY.year else f"{yy}/"}">{yy}</a>' for yy in years if yy != y)
        qas = [(f"Which car brand had the most recalls in {y}?", f"{nice(top_b[0])} had the most NHTSA safety recall campaigns in {label}, with {top_b[1]} recalls."),
               (f"Which car model had the most recalls in {y}?", f"The {nice(top_m[0][0])} {nice(top_m[0][1])} was included in the most recall campaigns in {label}: {top_m[1]}."),
               (f"How many car recalls were there in {y}?", f"NHTSA recorded {len(cs):,} vehicle recall campaigns for 2010-or-newer cars from major brands in {label}, covering about {tot_units:,} vehicles."),
               ("Does a high number of recalls mean a car is unsafe?", "Not necessarily. Brands that sell many models and many vehicles usually have more recalls, and a recall means the problem is being fixed for free. Check the recalls for your exact model year.")]
        body = f"""<h1>Most Recalled Cars of {e(label)}</h1><p class="lead">Car brands and models ranked by the number of official NHTSA safety recalls reported in {e(label)}. Based on {len(cs):,} recall campaigns{'. Updated ' + NOW_TXT if so_far else ''}.</p>
<div class="stats"><div class="stat"><span class="meta">Recall campaigns</span><b>{len(cs):,}</b></div><div class="stat"><span class="meta">Vehicles affected</span><b>{tot_units:,}</b></div><div class="stat"><span class="meta">"Do not drive" / "park outside"</span><b>{len(dnd)}</b></div></div>
<h2>Brands with the most recalls in {e(label)}</h2><div class="card" style="overflow-x:auto"><table style="border-collapse:collapse;width:100%"><tr><th align="left">#</th><th align="left">Brand</th><th align="left">Recalls</th></tr>{brow}</table></div>
<div class="ad"></div><h2>Models in the most recalls in {e(label)}</h2><div class="card" style="overflow-x:auto"><table style="border-collapse:collapse;width:100%"><tr><th align="left">#</th><th align="left">Model (all model years)</th><th align="left">Recalls</th></tr>{mrow}</table></div>
<h2>Biggest recalls of {e(label)} by vehicles affected</h2><div class="card" style="overflow-x:auto"><table style="border-collapse:collapse;width:100%"><tr><th align="left">Recall</th><th align="left">Manufacturer</th><th align="left">Vehicles</th><th align="left">Part</th></tr>{grow}</table></div>
{'<h2>Most urgent recalls of ' + e(label) + '</h2>' + ''.join(recall_card(c) for c in sorted(dnd, key=lambda c: c["date"], reverse=True)[:10]) if dnd else ''}
<div class="note"><b>How we count:</b> one recall campaign counts once for every brand and model it covers, by the date it was reported to NHTSA. Only 2010-and-newer vehicles from {len(CAR_MAKES)} major brands are included. A higher count does not by itself mean a car is less safe. <a href="/guides/how-we-make-this-site/">More about our data</a>.</div>
{faq_html(qas)}<h2>Other years</h2><div class="grid">{other}</div>"""
        path = "/cars/most-recalled/" if so_far else f"/cars/most-recalled/{y}/"
        page(path, f"Most Recalled Cars of {label} – Brands & Models Ranked"[:70],
             f"Which cars had the most recalls in {label}? {nice(top_b[0])} leads with {top_b[1]} recalls. Full ranking of brands, models and the biggest recalls from NHTSA data.", body,
             crumbs=[("Home", "/"), ("Car recalls", "/cars/"), (f"Most recalled {y}", None)], ld=faq_ld(qas),
             lastmod=max(c["date"] for c in cs))


def build_this_week(camps, food, prods):
    start = TODAY - datetime.timedelta(days=7)
    # NHTSA publishes car recalls 1-3 weeks after the report date, so cars use a 21-day window
    car_start = TODAY - datetime.timedelta(days=21)
    cars = sorted((c for c in camps.values() if c["date"] and c["date"] >= car_start), key=lambda c: c["date"], reverse=True)
    fd = [r for r in food if (d8(r.get("report_date")) or datetime.date.min) >= start]
    pr = [r for r in prods if (d8((r.get("RecallDate") or "")[:10].replace("-", "")) or datetime.date.min) >= start]
    car_html = "".join(recall_card(c) for c in cars[:40]) or ('<p class="meta">No new car recalls were published in the last 3 weeks. The most recent ones:</p>'
        + "".join(recall_card(c) for c in sorted((c for c in camps.values() if c["date"]), key=lambda c: c["date"], reverse=True)[:5]))
    food_html = "".join(f'<div class="card"><h3><a href="/food/{slug(r["recall_number"])}/">{e(r.get("recalling_firm",""))}: {e(re.split(r"[.;,]", sentence(r.get("product_description","")))[0][:90])}</a></h3><div class="meta">{fmt(d8(r.get("report_date")))} · {e(r.get("classification",""))}</div><p>{e(sentence(r.get("reason_for_recall",""))[:220])}</p></div>' for r in fd[:60]) or '<p class="meta">No new FDA food recalls in the last 7 days.</p>'
    prod_html = "".join(f'<div class="card"><h3><a href="/products/{slug(r.get("RecallNumber") or str(r.get("RecallID")))}/">{e(r.get("Title",""))}</a></h3><div class="meta">{e((r.get("RecallDate") or "")[:10])}</div></div>' for r in pr[:60]) or '<p class="meta">No new CPSC product recalls in the last 7 days.</p>'
    n = len(cars) + len(fd) + len(pr)
    body = f"""<h1>Recalls This Week</h1><p class="lead">{len(fd)} food and {len(pr)} product recalls reported from {fmt(start)} to {fmt(TODAY)}, plus {len(cars)} new car recalls from the last three weeks. Updated {NOW_TXT}.</p>
<h2>New car recalls since {fmt(car_start)} ({len(cars)})</h2>{car_html}<div class="ad"></div><h2>New food recalls ({len(fd)})</h2>{food_html}<h2>New product recalls ({len(pr)})</h2>{prod_html}
<div class="note">Recall data comes from NHTSA, the FDA and the CPSC. Agencies publish some recalls a few days after they start, so this list keeps growing during the week.</div>"""
    page("/this-week/", f"Recalls This Week ({TODAY.strftime('%b')} {TODAY.day}, {TODAY.year}) – Cars, Food & Products",
         f"New recalls this week: {len(fd)} food and {len(pr)} product recalls, plus {len(cars)} new car recalls. Official FDA, CPSC and NHTSA data.", body,
         crumbs=[("Home", "/"), ("This week", None)], lastmod=TODAY)


# ---------------------------------------------------------------- food (FDA)
def build_food():
    recs = json.loads((DATA / "fda_food.json").read_text(encoding="utf-8"))
    seen, items = set(), []
    for r in recs:
        if r.get("recall_number") in seen:
            continue
        seen.add(r.get("recall_number"))
        items.append(r)
    items.sort(key=lambda r: r.get("report_date", ""), reverse=True)
    cls_txt = {"Class I": "Most serious: could cause serious health problems or death.",
               "Class II": "May cause temporary or reversible health problems.",
               "Class III": "Unlikely to cause health problems."}
    for r in items:
        rn = r["recall_number"]
        prod = sentence(r.get("product_description", ""))
        short = re.split(r"[.;,]", prod)[0][:80] or "Food product"
        firm = r.get("recalling_firm", "")
        cl = r.get("classification", "")
        body = f"""<h1>{e(firm)} Recall: {e(short)}</h1><p class="lead">FDA recall {e(rn)} · reported {fmt(d8(r.get('report_date')))} · {e(r.get('status',''))}</p>
<div><span class="tag {'red' if cl=='Class I' else ''}">{e(cl)}</span><span class="tag">{e(r.get('voluntary_mandated',''))}</span></div>
{f'<div class="note"><b>{e(cl)}:</b> {e(cls_txt.get(cl,""))}</div>' if cl in cls_txt else ''}
<div class="card"><dl><dt>Product</dt><dd>{e(prod)}</dd><dt>Why it was recalled</dt><dd>{e(sentence(r.get('reason_for_recall','')))}</dd>
<dt>Where it was sold</dt><dd>{e(r.get('distribution_pattern',''))}</dd><dt>Lot codes / dates</dt><dd>{e(r.get('code_info',''))}</dd>
<dt>Quantity</dt><dd>{e(r.get('product_quantity',''))}</dd><dt>Company</dt><dd>{e(firm)}, {e(r.get('city',''))}, {e(r.get('state',''))}</dd>
<dt>Recall started</dt><dd>{fmt(d8(r.get('recall_initiation_date')))}</dd></dl></div><div class="ad"></div>
<div class="note"><b>What to do:</b> check the product name and lot codes above. If they match, do not eat it. Throw it away or return it to the store for a refund (<a href="/guides/what-to-do-food-recall/">full guide</a>). Source: <a href="https://www.accessdata.fda.gov/scripts/ires/index.cfm" rel="nofollow noopener" target="_blank">FDA Enforcement Report</a>.</div>"""
        page(f"/food/{slug(rn)}/", f"{firm} {short} Recall ({cl})"[:70], f"{firm} recalled {short}: {sentence(r.get('reason_for_recall',''))[:200]}", body,
             crumbs=[("Home", "/"), ("Food recalls", "/food/"), (rn, None)], lastmod=d8(r.get("report_date")))
    per = 60
    pages = [items[i:i + per] for i in range(0, len(items), per)]
    for i, chunk in enumerate(pages):
        cards = "".join(f'<div class="card"><h3><a href="/food/{slug(r["recall_number"])}/">{e(r.get("recalling_firm",""))}: {e(re.split(r"[.;,]", sentence(r.get("product_description","")))[0][:90])}</a></h3><div class="meta">{fmt(d8(r.get("report_date")))} · {e(r.get("classification",""))}</div><p>{e(sentence(r.get("reason_for_recall",""))[:220])}</p></div>' for r in chunk)
        pager = '<div class="pager">' + "".join(f'<a href="/food/{"" if j == 0 else f"page/{j+1}/"}">{j+1}</a>' for j in range(len(pages))) + "</div>"
        path = "/food/" if i == 0 else f"/food/page/{i+1}/"
        page(path, "Food Recalls Today – Latest FDA Recalls" + ("" if i == 0 else f" (page {i+1})"),
             "The latest FDA food recalls: what was recalled, why, lot codes and where it was sold. Updated daily.",
             f'<h1>Latest Food Recalls</h1><p class="lead">{len(items):,} FDA food recalls from the last two years, newest first. Updated {NOW_TXT}.</p>{cards}{pager}',
             crumbs=[("Home", "/"), ("Food recalls", None)], noindex=i > 0)
    ALL["food"] = items
    return items[:8], len(items)


# ---------------------------------------------------------------- products (CPSC)
def build_products():
    recs = json.loads((DATA / "cpsc.json").read_text(encoding="utf-8"))
    recs.sort(key=lambda r: r.get("RecallDate", ""), reverse=True)
    for r in recs:
        num = r.get("RecallNumber") or str(r.get("RecallID"))
        d = (r.get("RecallDate") or "")[:10]
        prods = r.get("Products") or []
        units = ", ".join(p.get("NumberOfUnits", "") for p in prods if p.get("NumberOfUnits"))
        hz = " ".join(h.get("Name", "") for h in r.get("Hazards") or [])
        rem = " ".join(h.get("Name", "") for h in r.get("Remedies") or [])
        sold = " ".join(h.get("Name", "") for h in r.get("Retailers") or [])
        inj = " ".join(h.get("Name", "") for h in r.get("Injuries") or [])
        body = f"""<h1>{e(r.get('Title',''))}</h1><p class="lead">CPSC recall {e(num)} · {e(d)}</p>
<div class="card"><dl><dt>What was recalled</dt><dd>{e(r.get('Description',''))}</dd><dt>Hazard</dt><dd>{e(hz)}</dd><dt>What to do</dt><dd>{e(rem)}</dd>
{f'<dt>Units</dt><dd>{e(units)}</dd>' if units else ''}{f'<dt>Where it was sold</dt><dd>{e(sold)}</dd>' if sold else ''}{f'<dt>Injuries reported</dt><dd>{e(inj)}</dd>' if inj else ''}
<dt>Company contact</dt><dd>{e(r.get('ConsumerContact',''))}</dd></dl></div><div class="ad"></div>
<div class="note">Official notice: <a href="{e(r.get('URL',''))}" rel="nofollow noopener" target="_blank">CPSC recall page</a>. <a href="/guides/what-to-do-product-recall/">What to do with a recalled product</a>.</div>"""
        page(f"/products/{slug(num)}/", (r.get("Title", "") or "Product recall")[:70], (r.get("Description", "") or "")[:250], body,
             crumbs=[("Home", "/"), ("Product recalls", "/products/"), (num, None)], lastmod=d8(d.replace("-", "")))
    per = 60
    pages = [recs[i:i + per] for i in range(0, len(recs), per)]
    for i, chunk in enumerate(pages):
        cards = "".join(f'<div class="card"><h3><a href="/products/{slug(r.get("RecallNumber") or str(r.get("RecallID")))}/">{e(r.get("Title",""))}</a></h3><div class="meta">{e((r.get("RecallDate") or "")[:10])}</div></div>' for r in chunk)
        pager = '<div class="pager">' + "".join(f'<a href="/products/{"" if j == 0 else f"page/{j+1}/"}">{j+1}</a>' for j in range(len(pages))) + "</div>"
        path = "/products/" if i == 0 else f"/products/page/{i+1}/"
        page(path, "Product Recalls Today – Latest CPSC Recalls" + ("" if i == 0 else f" (page {i+1})"),
             "The latest consumer product recalls from the CPSC: toys, furniture, appliances and more. Updated daily.",
             f'<h1>Latest Product Recalls</h1><p class="lead">{len(recs):,} CPSC consumer product recalls since 2022. Updated {NOW_TXT}.</p>{cards}{pager}',
             crumbs=[("Home", "/"), ("Product recalls", None)], noindex=i > 0)
    ALL["prods"] = recs
    return recs[:8], len(recs)



# ---------------------------------------------------------------- guides
def build_guides():
    for g in GUIDES:
        others = "".join(f'<a href="/guides/{o["slug"]}/">{e(o["title"])}</a>' for o in GUIDES if o["slug"] != g["slug"] and o["section"] in (g["section"], "general"))[:4000]
        body = (f'<h1>{e(g["title"])}</h1><p class="lead">{e(g["desc"])}</p><article class="card" style="padding:20px 24px">{g["body"]}</article>'
                f'<div class="ad"></div>{faq_html(g["faq"])}<h2>More guides</h2><div class="grid">{others}</div>')
        page(f'/guides/{g["slug"]}/', f'{g["title"]}'[:70], g["desc"], body,
             crumbs=[("Home", "/"), ("Guides", "/guides/"), (g["title"][:40], None)],
             ld=faq_ld(g["faq"]) + [{"@context": "https://schema.org", "@type": "Article", "headline": g["title"][:110], "description": g["desc"],
                                      "publisher": {"@type": "Organization", "name": SITE}}])
    secs = [("cars", "Cars"), ("food", "Food"), ("products", "Products"), ("general", "General")]
    body = "<h1>Recall Guides</h1><p class=\"lead\">Plain-English guides on checking recalls, getting free repairs and refunds, and staying safe.</p>" + "".join(
        f'<h2>{t}</h2>' + "".join(f'<div class="card"><h3><a href="/guides/{g["slug"]}/">{e(g["title"])}</a></h3><p>{e(g["desc"])}</p></div>' for g in GUIDES if g["section"] == k)
        for k, t in secs)
    page("/guides/", "Recall Guides – Free Repairs, Refunds & Safety Tips", "Plain-English guides on car, food and product recalls: how to check, how to get free repairs and refunds.", body,
         crumbs=[("Home", "/"), ("Guides", None)])


# ---------------------------------------------------------------- static pages
def build_static(cars, food, prods):
    (car_latest, ncar), (food_latest, nfood), (prod_latest, nprod) = cars, food, prods
    car_html = "".join(f'<div class="card"><h3><a href="/recall/{slug(c["camp"])}/">Recall {e(c["camp"])} · {e(c["mfr"])}</a></h3><div class="meta">{fmt(c["date"])}</div><p>{e(c["defect"][:200])}…</p></div>' for c in car_latest[:6])
    food_html = "".join(f'<div class="card"><h3><a href="/food/{slug(r["recall_number"])}/">{e(r.get("recalling_firm",""))}</a></h3><div class="meta">{fmt(d8(r.get("report_date")))}</div><p>{e(sentence(r.get("reason_for_recall",""))[:180])}</p></div>' for r in food_latest[:6])
    prod_html = "".join(f'<div class="card"><h3><a href="/products/{slug(r.get("RecallNumber") or str(r.get("RecallID")))}/">{e(r.get("Title",""))}</a></h3><div class="meta">{e((r.get("RecallDate") or "")[:10])}</div></div>' for r in prod_latest[:6])
    body = f"""<div class="hero"><h1>Is your car, food or product recalled?</h1><p class="lead">Every official U.S. recall in one place, in plain English. Pick your car to see its recalls and known problems.</p>{finder_html()}</div>
<div class="tiles"><a href="/cars/">🚗 Car recalls<span>{ncar:,} recalls + owner complaints</span></a><a href="/food/">🥫 Food recalls<span>{nfood:,} FDA recalls</span></a><a href="/products/">🧸 Product recalls<span>{nprod:,} CPSC recalls</span></a></div>
<p class="meta">Updated {NOW_TXT} from NHTSA, FDA and CPSC data. See <a href="/this-week/">all recalls this week</a> or the <a href="/cars/most-recalled/">most recalled cars of {TODAY.year}</a>.</p>
<h2>Helpful guides</h2><div class="grid">{''.join(f'<a href="/guides/{g["slug"]}/">{e(g["title"])}</a>' for g in GUIDES[:6])}</div>
<div class="ad"></div><h2>Newest food recalls</h2>{food_html}<h2>Newest product recalls</h2>{prod_html}<h2>Newest car recalls</h2>{car_html}"""
    page("/", "Today's Recalls – Car, Food & Product Recalls Updated Daily", "Search official U.S. recalls for cars, food and consumer products, explained in plain English and updated every day.", body,
         ld=[{"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/"}])
    static = {
        "/about/": ("About Today's Recalls", f"<h1>About {SITE}</h1><p>{SITE} makes official U.S. safety recalls easy to find. Every day we collect new recall notices published by the National Highway Traffic Safety Administration (NHTSA), the Food and Drug Administration (FDA) and the Consumer Product Safety Commission (CPSC), and organize them by vehicle, food product and consumer product.</p><p>Government recall notices are often hard to search. We present the same official information in a cleaner format, with links back to the original source so you can verify every detail.</p><p>We are an independent website. We are not affiliated with, endorsed by, or acting on behalf of any government agency or manufacturer. Recall information can change, so always confirm with the official source or the manufacturer before acting.</p>"),
        "/privacy/": ("Privacy Policy", f"<h1>Privacy Policy</h1><p>Last updated {NOW_TXT}.</p><p>{SITE} does not require you to create an account and does not ask for personal information.</p><h2>Advertising and cookies</h2><p>We use Google AdSense to show ads. Google and its partners use cookies to serve ads based on your prior visits to this and other websites. Google's use of advertising cookies enables it and its partners to serve ads based on your visits to this site and/or other sites on the Internet. You can opt out of personalized advertising by visiting <a href=\"https://www.google.com/settings/ads\" rel=\"nofollow noopener\">Google Ads Settings</a>, or opt out of some third-party vendors' use of cookies at <a href=\"https://www.aboutads.info/choices/\" rel=\"nofollow noopener\">aboutads.info</a>. See <a href=\"https://policies.google.com/technologies/partner-sites\" rel=\"nofollow noopener\">how Google uses information from sites that use its services</a>.</p><h2>Analytics and logs</h2><p>Our hosting provider may keep standard server logs (such as IP address, browser type and pages visited) for security and performance.</p><h2>Contact</h2><p>Questions about this policy? See our <a href=\"/contact/\">contact page</a>.</p>"),
        "/terms/": ("Terms of Use", f"<h1>Terms of Use</h1><p>Last updated {NOW_TXT}.</p><p>The information on {SITE} is provided for general information only. It is based on public data published by U.S. government agencies and may contain errors or be out of date. It is not legal, medical or professional advice. Always confirm recall details with the official agency or the manufacturer. We are not responsible for decisions made based on this website. Government data used on this site is in the public domain; links to official sources are provided on each page.</p>"),
        "/contact/": ("Contact", f"<h1>Contact</h1><p>Found a mistake or have a question? Email us at <b>contact@{BASE.split('//')[-1]}</b>. We read every message.</p><p>For questions about a specific recall or repair, please contact the manufacturer or the agency listed on the recall page.</p>"),
    }
    for p, (t, b) in static.items():
        page(p, f"{t} | {SITE}", t, b, crumbs=[("Home", "/"), (t, None)])
    # 404, robots, sitemaps, ads.txt placeholder
    (OUT / "404.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Not found</title><p style="font-family:sans-serif">Page not found. <a href="{PREFIX}/">Go to {SITE}</a>.</p>', encoding="utf-8")
    # IndexNow (Bing, Yandex, Seznam...): key file + fresh URLs, pinged by the workflow after deploy
    (OUT / "fceba00a558ff14951cc94ed14fa4418.txt").write_text("fceba00a558ff14951cc94ed14fa4418", encoding="utf-8")
    fresh = ["/", "/this-week/", "/cars/", "/food/", "/products/", "/cars/most-recalled/"] + [p for p, lm in SITEMAP if lm and lm >= TODAY - datetime.timedelta(days=3)]
    fresh = list(dict.fromkeys(fresh))
    (OUT / "indexnow-urls.txt").write_text("\n".join(BASE + p for p in fresh[:9000]) + "\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if ADSENSE:
        (OUT / "ads.txt").write_text(f"google.com, {ADSENSE.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")


def write_sitemaps():
    chunks = [SITEMAP[i:i + 40000] for i in range(0, len(SITEMAP), 40000)]
    idx = []
    for i, ch in enumerate(chunks):
        name = f"sitemap-{i+1}.xml"
        (OUT / name).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                "".join(f"<url><loc>{e(BASE + p)}</loc>{f'<lastmod>{lm.isoformat()}</lastmod>' if lm else ''}</url>\n" for p, lm in ch) + "</urlset>\n", encoding="utf-8")
        idx.append(name)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                     "".join(f"<sitemap><loc>{BASE}/{n}</loc><lastmod>{TODAY.isoformat()}</lastmod></sitemap>\n" for n in idx) + "</sitemapindex>\n", encoding="utf-8")


if __name__ == "__main__":
    keep = {".git", "CNAME"}
    if OUT.exists():
        for p in OUT.iterdir():
            if p.name in keep:
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(exist_ok=True)
    cars = build_cars()
    food = build_food()
    prods = build_products()
    build_guides()
    build_this_week(ALL["camps"], ALL["food"], ALL["prods"])
    build_static(cars, food, prods)
    write_sitemaps()
    print("pages", len(SITEMAP))
