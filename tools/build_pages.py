#!/usr/bin/env python3
"""Builds the AlphaPigs content pages (product, guides, industries, compare, /es/).

Run from the repo root:  python3 tools/build_pages.py
Every fact here comes from the live home page / approved product facts.
Do not add prices, lead times, dimensions or weights that are not approved.
"""
import json
import math
import os
from html import escape

SITE = "https://alphapigs.com"
TODAY = "2026-12-04"
PHONE_TEL = "+19566063296"
PHONE = "(956) 606-3296"
EMAIL = "sales@alphapigs.com"
MAKE_HOOK = "https://hook.us2.make.com/9k4k93ikzia3uqc8kgke6m18xapy2o84"
ASSET_V = "20261230"

# Calculator rules — must match src/main.js.
MATERIALS = [("Cement", 94), ("Fly ash", 65), ("Lime", 60), ("Catalyst", 50),
             ("Barite", 130), ("Slag", 75), ("Bentonite", 55)]
FILL_LOW, FILL_HIGH, MAX_TONS = 0.90, 0.95, 190


def js_round(x):
    return math.floor(x + 0.5)


def per_pig(density):
    full = 4100 * density / 2000
    return min(full * FILL_LOW, MAX_TONS), min(full * FILL_HIGH, MAX_TONS), full


def per_pig_text(name, es=False):
    density = dict(MATERIALS)[name]
    low, high, _ = per_pig(density)
    lo, hi = js_round(low), js_round(high)
    if lo == hi:
        return f"hasta {hi} t (límite de peso)" if es else f"up to {hi} tons (weight limit)"
    return f"{lo}–{hi} t" if es else f"{lo}–{hi} tons"


def pigs_needed(name, tons):
    low, _, _ = per_pig(dict(MATERIALS)[name])
    return max(1, math.ceil(tons / low))


ORG = {"@id": f"{SITE}/#org"}

ANALYTICS = """<!-- Google Analytics 4 (GA4) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-CRDF1V97HQ"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-CRDF1V97HQ');
</script>
<!-- Google Tag Manager (GTM-57CR99B7). Do not add a GA4 tag inside GTM: GA4 is already loaded above. -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-57CR99B7"></script>"""

NAV_EN = [("/horizontal-storage-silo/", "The AP-4100"), ("/#calc", "Calculator"),
          ("/guides/", "Guides"), ("/es/", "Español")]
NAV_ES = [("/es/#pig", "El AP-4100"), ("/es/#capacidad", "Capacidad"),
          ("/es/#preguntas", "Preguntas"), ("/", "English")]

FOOTER_LINKS_EN = [
    ("Product", [("/horizontal-storage-silo/", "AP-4100 horizontal storage silo"),
                 ("/#calc", "Pig calculator"), ("/#specs", "Spec sheet"), ("/#quote", "Get a quote")]),
    ("Guides", [("/guides/what-is-a-storage-pig/", "What is a storage pig (guppy)?"),
                ("/guides/storage-pig-capacity/", "How many tons does a pig hold?"),
                ("/guides/horizontal-pig-vs-vertical-silo/", "Horizontal pig vs. vertical silo"),
                ("/compare/storage-pig-brands/", "Comparing storage pig brands")]),
    ("Industries", [("/industries/oil-and-gas/", "Oil & gas"),
                    ("/industries/ready-mix-concrete/", "Ready-mix & concrete"),
                    ("/industries/soil-stabilization/", "Soil stabilization"),
                    ("/es/", "En español")]),
]


def header(lang):
    nav = NAV_ES if lang == "es" else NAV_EN
    quote = ("/es/#cotizar", "Cotizar") if lang == "es" else ("/#quote", "Get a quote")
    links = "\n".join(f'      <a href="{h}">{escape(t)}</a>' for h, t in nav)
    home = "/es/" if lang == "es" else "/"
    return f"""<header class="ph">
  <div class="ph-in">
    <a class="ph-logo" href="{home}" aria-label="AlphaPigs home"><img src="/logo/AlphaPigs-logo-correct.png" alt="AlphaPigs" width="160" height="32"></a>
    <nav aria-label="Main">
{links}
      <a class="ph-cta" href="{quote[0]}">{quote[1]}</a>
    </nav>
  </div>
</header>"""


def footer(lang):
    if lang == "es":
        cols = [("Producto", [("/es/#pig", "Silo horizontal AP-4100"), ("/es/#capacidad", "Capacidad por material"),
                              ("/es/#cotizar", "Cotizar")]),
                ("English", [("/", "AlphaPigs home"), ("/horizontal-storage-silo/", "AP-4100 specs"),
                             ("/guides/", "Guides")])]
        tag = "Silos horizontales portátiles · Cemento · Catalizador · Polvos"
        copy = "© 2026 Prone Industries LLC. AlphaPigs<sup>™</sup> es una marca de Prone Industries LLC."
    else:
        cols = FOOTER_LINKS_EN
        tag = "Portable storage pigs · Cement · Catalyst · Powders"
        copy = "© 2026 Prone Industries LLC. AlphaPigs<sup>™</sup> is a trademark of Prone Industries LLC."
    col_html = "".join(
        f'<div><h2>{escape(t)}</h2><ul>' + "".join(f'<li><a href="{h}">{escape(x)}</a></li>' for h, x in links) + "</ul></div>"
        for t, links in cols)
    return f"""<footer class="pf">
  <div class="pf-in">
    <div class="pf-brand">
      <img src="/logo/AlphaPigs-logo-correct.png" alt="AlphaPigs" width="160" height="32">
      <p>{tag}</p>
      <p><a href="tel:{PHONE_TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
    {col_html}
  </div>
  <p class="pf-copy">{copy}</p>
</footer>"""


def breadcrumb(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(items)]}


def article(path, headline, desc, lang="en"):
    return {"@type": "Article", "headline": headline, "description": desc, "inLanguage": lang,
            "mainEntityOfPage": SITE + path, "image": f"{SITE}/uploads/AlphaPigs-v2.jpg",
            "datePublished": TODAY, "dateModified": TODAY, "author": ORG, "publisher": ORG}


def faq_ld(pairs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def faq_html(pairs):
    return "\n".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in pairs)


def cta(lang="en", text=None):
    if lang == "es":
        return f"""<aside class="cta"><div><h2>{text or "Cuéntanos el trabajo. Te cotizamos el pig."}</h2>
<p>Una persona real te responde en un día hábil. Atendemos en español.</p></div>
<div class="cta-btns"><a class="btn" href="/es/#cotizar">Cotizar →</a><a class="btn btn-ghost" href="tel:{PHONE_TEL}">{PHONE}</a></div></aside>"""
    return f"""<aside class="cta"><div><h2>{text or "Tell us the job. We'll price the pig."}</h2>
<p>Sold factory-direct. A real person answers within one business day.</p></div>
<div class="cta-btns"><a class="btn" href="/#quote">Get a quote →</a><a class="btn btn-ghost" href="tel:{PHONE_TEL}">{PHONE}</a></div></aside>"""


def capacity_table(names=None, es=False):
    names = names or [m for m, _ in MATERIALS]
    head = ("<tr><th>Material</th><th>Densidad usada (lb/ft³)</th><th>Estimado por pig (90–95 %)</th></tr>" if es else
            "<tr><th>Material</th><th>Density used (lb/ft³)</th><th>Estimate per pig (90–95% fill)</th></tr>")
    es_names = {"Cement": "Cemento", "Fly ash": "Ceniza volante (fly ash)", "Lime": "Cal", "Catalyst": "Catalizador",
                "Barite": "Barita", "Slag": "Escoria (slag)", "Bentonite": "Bentonita"}
    rows = "".join(
        f"<tr><td>{escape(es_names[n] if es else n)}</td><td>{dict(MATERIALS)[n]}</td><td>{per_pig_text(n, es)}</td></tr>"
        for n in names)
    return f'<div class="tbl"><table>{head}{rows}</table></div>'


def page(path, *, title, desc, h1, eyebrow, lede, body, ld, lang="en", alternates=None, image="/uploads/AlphaPigs-v2.webp",
         image_alt="AlphaPigs AP-4100 horizontal storage pig on a job site"):
    alt_links = ""
    if alternates:
        alt_links = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{p}">' for l, p in alternates)
    graph = {"@context": "https://schema.org", "@graph": ld}
    hero = f'<img class="hero-img" src="{image}" alt="{escape(image_alt)}" width="1600" height="1280" fetchpriority="high">' if image else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
{ANALYTICS}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{SITE}{path}">
{alt_links}
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#9E1B1F">
<link rel="icon" href="/logo/AlphaPigs-logo-correct.png" type="image/png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="AlphaPigs">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/uploads/AlphaPigs-v2.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{json.dumps(graph, ensure_ascii=False, indent=1)}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@600;700;800&display=swap">
<link rel="stylesheet" href="/src/pages.css?v={ASSET_V}">
<script src="/src/pages.js?v={ASSET_V}" defer></script>
</head>
<body>
<a class="skip" href="#main">{"Saltar al contenido" if lang == "es" else "Skip to content"}</a>
{header(lang)}
<main id="main">
<section class="hero">
  <div class="hero-in">
    <div>
      <p class="eyebrow">{escape(eyebrow)}</p>
      <h1>{escape(h1)}</h1>
      <p class="lede">{lede}</p>
    </div>
    {hero}
  </div>
</section>
<article class="body">
{body}
</article>
</main>
{footer(lang)}
</body>
</html>
"""


def write(path, html):
    out = path.strip("/")
    out = os.path.join(out, "index.html") if out else "index.html"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(html)
    print("wrote", out)


# ---------------------------------------------------------------------------
# Shared approved facts
SPECS = [
    ("Nominal capacity", "4,100 cubic feet (± 3%)"),
    ("Compartments", "Single (1) compartment"),
    ("Recommended working capacity", "170 to 190 US tons. Fluidization, pneumatic expansion (\"fluffing\") and bulk-density variances mean the pig is never filled to 100% of its volume."),
    ("Overloading", "Loading above the recommended range voids all warranties and risks deforming the landing gear, supports and shell."),
    ("Shell", "Carbon steel, 3/16\" smooth exterior, internal structural rings and external top-shell stiffeners"),
    ("Barite", "A 1/4\" heavy-duty steel shell is recommended for barite (density and pneumatic abrasion)"),
    ("Pressure", "15 PSI operating; 27 PSI test"),
    ("Manhole", "One (1) 20\" Knappco cast aluminum pressure cover with six (6) cam-type hold-downs, at the center hopper"),
    ("Discharge cones", "Six (6) 45° conical hoppers with flanged bottoms for 6\" butterfly valves"),
    ("Aeration", "Solimar #5055 fluidizer plate at each hopper (30\" carbon steel plate with 7 silicone fluidizer disks), or 30\" cotton aeration pads on request"),
    ("Discharge piping", "5\" Schedule 40 steel pipe, aluminum adapter and cap at the rear, cleanout port at the front; 6\" butterfly valve at each hopper, operated from the roadside"),
    ("Valve access", "BTI EasyAccess multi-angle neck extensions (0°–45°) on the hopper valves: no crawling under the pig, clear of hot air lines (standard)"),
    ("Valve handles", "BTI HD (heavy-duty) curved valve handles with composite trigger and stainless steel lever tip (standard)"),
    ("Air control", "Steel air line on the curbside, dual check valves and a tee for a portable blower"),
    ("Blow-down", "Dedicated 4\" steel blow-down line at the rear"),
    ("Fill lines", "Four (4) 4\" steel fill lines with 4\" butterfly valves — two at the front, two at the rear"),
    ("Gauges", "Dual liquid-filled 0–30 PSI pressure gauges on the roadside"),
    ("Dimensions", "55 ft long · 102 in wide · 13 ft 9 in high"),
    ("Landing gear", "Ten (10) screw-type jacks with sand shoes that adjust to different heights"),
    ("Axle and suspension", "One (1) Meritor 5\" round axle, 25,000 lb, 77½\" track; two (2) 8-leaf springs"),
    ("Brakes", "Air-actuated S-cam, 30/30 chambers, automatic slack adjusters"),
    ("Wheels and tires", "Four (4) 22.5 × 8.25 steel disc wheels, 11R22.5 14-ply radial tires"),
    ("Upper coupler", "3/8\" plate with 2\" kingpin"),
    ("Lighting and access", "12 V Grote lighting, 7-way connector, conspicuity tape; roadside ladder, internal ladder and walkway platform"),
    ("Blower", "Optional blower package, quoted separately from the pig"),
    ("Ordering", "Built to order; lead time confirmed with your quote"),
    ("Moving", "Not designed to transport material. May only be moved empty, escorted by a trailing vehicle."),
]


def spec_table(specs):
    rows = "".join(f"<tr><th scope=\"row\">{escape(k)}</th><td>{escape(v)}</td></tr>" for k, v in specs)
    return f'<div class="tbl"><table class="spec">{rows}</table></div>'


SAFETY = '<p class="note"><strong>Safety:</strong> the pig is not designed to transport material. It may only be moved empty, escorted by a trailing vehicle.</p>'
ESTIMATE = '<p class="note">Estimates only. Densities are typical values and change with moisture and compaction. Pigs are filled to 90–95% of volume and never loaded past 190 tons. Our team confirms the final sizing with your quote.</p>'


# ---------------------------------------------------------------------------
def build_product():
    path = "/horizontal-storage-silo/"
    title = "AP-4100 Horizontal Storage Silo (Storage Pig) for Sale | AlphaPigs"
    desc = "The AlphaPig AP-4100: a 4,100 ft³ portable horizontal storage silo for cement and dry bulk. Full specs, capacity by material, delivery and quotes."
    faqs = [
        ("Is the AP-4100 the same as a guppy?", "Yes. Guppy, storage pig and portable horizontal silo are industry names for the same kind of towable dry bulk storage unit. The AP-4100 is a 4,100-cubic-foot horizontal storage pig."),
        ("How many tons of cement does the AP-4100 hold?", f"About {per_pig_text('Cement')} of Portland cement, an estimate based on filling 90–95% of the 4,100 ft³ volume. The pig is never loaded past 190 tons."),
        ("Do I need a level concrete pad?", "No. The pig stands on screw-jack legs that adjust to different heights, so it can be leveled where it sits."),
        ("Do you deliver?", "Yes. We deliver to your door, at your yard or job site, or you can pick up in Laredo, Texas. Include the job location in your quote request."),
        ("Is the AP-4100 in stock?", "Every AlphaPig is built to order. Lead time is confirmed with your quote."),
        ("Can I get a blower?", "Yes. A blower package is available as an option, quoted separately from the pig."),
        ("How big is the AP-4100?", "55 feet long, 102 inches wide and 13 feet 9 inches high."),
        ("Can I move it full?", "No. The pig is not designed to transport material. It may only be moved empty, escorted by a trailing vehicle."),
        ("Do you rent or lease the AP-4100?", "No. AlphaPigs sells only, factory-direct, to end users, distributors and rental and leasing companies."),
        ("What comes standard on the AP-4100?", "BTI EasyAccess multi-angle neck extensions (0°–45°) and BTI HD Handles on the hopper valves, and a Solimar #5055 fluidizer plate at each hopper (30-inch cotton aeration pads on request)."),
    ]
    body = f"""
<h2>A storage pig built for repeated jobs</h2>
<p>The AP-4100 is AlphaPigs' horizontal storage silo, the portable "pig" (also called a guppy) that keeps cement and other dry bulk powders sealed, dry and ready on site. It is built from heavy-gauge, high-tensile steel with an engineered hopper aeration system for flow and a high-capacity pneumatic manifold for balanced loading and discharge. Its low profile suits sites where overhead clearance is restricted.</p>
<ul class="ticks">
<li><strong>Industrial-grade construction:</strong> reinforced structural steel shell built for high-volume cycles.</li>
<li><strong>Fluidization:</strong> engineered hopper aeration keeps powders flowing and prevents bridging.</li>
<li><strong>Pneumatic transfer:</strong> four fill lines and six discharge hoppers for balanced loading and discharge.</li>
<li><strong>Low profile:</strong> maximum cubic capacity in a space-saving footprint.</li>
</ul>

<h2>What goes in an AP-4100</h2>
<p>Portland cement, fly ash, slag, lime, bentonite, barite, catalysts and mineral &amp; chemical powders. For other powders, send us the material and a person follows up.</p>

<h2>Capacity by material</h2>
<p>How many tons fit depends on the material's bulk density. These are the same estimates the <a href="/#calc">pig calculator</a> uses:</p>
{capacity_table()}
{ESTIMATE}
<p>More detail in <a href="/guides/storage-pig-capacity/">How many tons does a 4,100 ft³ storage pig hold?</a></p>

<h2>AP-4100 specifications</h2>
{spec_table(SPECS)}
<p>Full drawings, options and a printable spec sheet come with every quote.</p>

<h2>Delivery and setup</h2>
<p>We deliver to your door — your yard or the job site — or you can pick up in Laredo, Texas. The pig stands on ten screw-type jacks with sand shoes that adjust to different heights, so it can be leveled on the ground where it sits. A bulk tanker fills it pneumatically through the fill lines, and crews discharge on demand through the hoppers.</p>
{SAFETY}

<h2>Standard on every AlphaPig</h2>
<p>These come standard on the AP-4100, not as extras on the quote:</p>
<ul class="ticks">
<li><strong>BTI EasyAccess multi-angle neck extensions.</strong> The hopper valve stems angle from 0° to 45°, so crews open and close the valves standing up — no crawling under the pig and clear of hot air supply lines.</li>
<li><strong>BTI HD Handles.</strong> Heavy-duty curved valve handles with a composite trigger and stainless steel lever tip.</li>
<li><strong>Solimar #5055 fluidizer plates.</strong> A 30" carbon steel plate with 7 silicone fluidizer disks at each hopper, in place of fabric aeration pads. Prefer 30" cotton pads? Ask for them with your quote.</li>
</ul>
<p class="note">BTI, EasyAccess and Solimar are brands of their respective manufacturers (Bulk Tank Inc. and Solimar Pneumatics).</p>

<h2>Custom paint and your logo</h2>
<p>You can request custom paint and your company logo with your quote. Our team confirms the options.</p>

<h2>Who buys the AP-4100</h2>
<ul class="ticks">
<li><strong>End users:</strong> contractors, plant operators and service companies who want storage on their own schedule.</li>
<li><strong>Distributors:</strong> equipment dealers and bulk-handling distributors who stock and resell.</li>
<li><strong>Rental &amp; leasing companies:</strong> fleets that buy pigs to rent out to their own customers.</li>
</ul>
<p>AlphaPigs sells only, factory-direct. We do not rent or lease units.</p>

<h2>Questions</h2>
{faq_html(faqs)}
{cta()}
"""
    ld = [{"@type": "Product", "name": "AlphaPig AP-4100 Horizontal Storage Silo", "sku": "AP-4100",
           "brand": {"@type": "Brand", "name": "AlphaPigs"}, "manufacturer": ORG,
           "image": f"{SITE}/uploads/AlphaPigs-v2.jpg", "url": SITE + path,
           "depth": {"@type": "QuantitativeValue", "value": 55, "unitCode": "FOT"},
           "width": {"@type": "QuantitativeValue", "value": 102, "unitCode": "INH"},
           "height": {"@type": "QuantitativeValue", "value": 165, "unitCode": "INH"},
           "category": "Portable dry bulk storage silo",
           "alternateName": ["AlphaPig", "Guppy", "Storage pig", "Portable horizontal silo", "Portable cement silo"],
           "description": "4,100 cubic-foot portable horizontal storage pig (silo) for cement, fly ash, slag, lime, bentonite, barite, catalysts and mineral & chemical powders.",
           "additionalProperty": [{"@type": "PropertyValue", "name": k, "value": v} for k, v in SPECS if k not in ("Overloading", "Moving", "Blower", "Ordering")],
           "offers": {"@type": "AggregateOffer", "availability": "https://schema.org/MadeToOrder", "priceCurrency": "USD",
                      "seller": ORG, "businessFunction": "http://purl.org/goodrelations/v1#Sell"}},
          faq_ld(faqs), breadcrumb([("AlphaPigs", "/"), ("AP-4100 horizontal storage silo", path)])]
    write(path, page(path, title=title, desc=desc, h1="AP-4100 horizontal storage silo", eyebrow="The AlphaPig · 4,100 ft³",
                     lede="A portable horizontal storage pig for cement and dry bulk powders. Delivered to your site, filled pneumatically, discharged on demand and moved to the next job — empty.",
                     body=body, ld=ld))


def build_what_is():
    path = "/guides/what-is-a-storage-pig/"
    title = "What Is a Storage Pig (Guppy)? Portable Horizontal Silos Explained | AlphaPigs"
    desc = "A storage pig, or guppy, is a portable horizontal silo that keeps cement and dry bulk on site. How it works, what it stores and who uses one."
    faqs = [
        ("What is a storage pig?", "A storage pig is a portable horizontal silo that holds cement or other dry bulk powder on a job site or plant. Bulk tankers fill it pneumatically, and crews discharge material on demand."),
        ("Why is it called a guppy?", "Guppy and pig are industry nicknames for the same kind of low, towable horizontal storage silo. The 4,100 ft³ size is the one most crews know as a guppy."),
        ("What is the difference between a storage pig and a pneumatic tanker?", "A tanker hauls material over the road. A storage pig stays on site and stores material between deliveries. An AlphaPig is not designed to transport material and may only be moved empty."),
    ]
    body = f"""
<p class="tldr"><strong>Short answer:</strong> a storage pig — also called a <em>guppy</em>, <em>portable horizontal silo</em> or <em>portable cement silo</em> — is a low, towable steel silo that stores cement and other dry bulk powders on site, so the job doesn't stop while it waits for the next tanker.</p>

<h2>How a storage pig works</h2>
<ol class="steps">
<li><strong>Delivered and set.</strong> The pig arrives empty and is set on its legs. An AlphaPig uses screw-jack legs that adjust to different heights, so it can be leveled where it sits.</li>
<li><strong>Filled pneumatically.</strong> A bulk tanker blows material in through the fill lines. The AP-4100 has four 4" fill lines for balanced loading.</li>
<li><strong>Kept flowing.</strong> An aeration system in the hoppers fluidizes the powder so it doesn't bridge or pack.</li>
<li><strong>Discharged on demand.</strong> Material leaves through the hoppers and discharge piping to the plant, mixer or process.</li>
<li><strong>Moved to the next job — empty.</strong> Pigs are not designed to transport material. An AlphaPig may only be moved empty, escorted by a trailing vehicle.</li>
</ol>

<h2>What a storage pig holds</h2>
<p>Portland cement, fly ash, slag, lime, bentonite, barite, catalysts and other mineral and chemical powders. A 4,100 ft³ pig holds roughly {per_pig_text('Cement')} of cement; lighter powders mean fewer tons, heavier ones like barite hit the weight limit first. See <a href="/guides/storage-pig-capacity/">how many tons a pig holds</a>.</p>

<h2>Who uses storage pigs</h2>
<ul class="ticks">
<li><a href="/industries/ready-mix-concrete/">Ready-mix and concrete</a> — extra cement and fly ash capacity at batch plants.</li>
<li><a href="/industries/oil-and-gas/">Oil and gas</a> — well cement, barite and bentonite staged at the pad.</li>
<li><a href="/industries/soil-stabilization/">Soil stabilization</a> — lime and cement on hand for road building and site prep.</li>
<li>Construction, refining and petrochem (catalyst change-outs), mining, power and utilities, and chemical plants.</li>
</ul>

<h2>Why horizontal?</h2>
<p>A horizontal pig stays low, so it fits where overhead clearance is restricted, and it can be moved from job to job when empty. For a side-by-side look, read <a href="/guides/horizontal-pig-vs-vertical-silo/">horizontal pig vs. vertical silo</a>.</p>

<h2>Buying a storage pig</h2>
<p>AlphaPigs builds the <a href="/horizontal-storage-silo/">AP-4100</a>, a 4,100 ft³ horizontal storage pig sold factory-direct to end users, distributors and rental &amp; leasing companies, and delivered to your yard or job site. Use the <a href="/#calc">calculator</a> to estimate how many pigs your job needs.</p>

<h2>Questions</h2>
{faq_html(faqs)}
{cta()}
"""
    ld = [article(path, "What is a storage pig (guppy)?", desc), faq_ld(faqs),
          breadcrumb([("AlphaPigs", "/"), ("Guides", "/guides/"), ("What is a storage pig?", path)])]
    write(path, page(path, title=title, desc=desc, h1="What is a storage pig (guppy)?", eyebrow="Guide",
                     lede="Pig, guppy, portable horizontal silo: names for the same towable unit that keeps dry bulk on site. Here's how it works.",
                     body=body, ld=ld))


def build_capacity():
    path = "/guides/storage-pig-capacity/"
    title = "How Many Tons Does a 4,100 ft³ Storage Pig Hold? | AlphaPigs"
    desc = "Tons per 4,100 ft³ storage pig for cement, fly ash, lime, slag, bentonite, barite and catalyst, the formula behind it, and how many pigs a job needs."
    n600 = pigs_needed("Cement", 600)
    low_c, high_c, full_c = per_pig(94)
    faqs = [
        ("How many tons of cement fit in a 4,100 ft³ pig?", f"About {per_pig_text('Cement')}. At 94 lb/ft³, 4,100 ft³ is about {js_round(full_c)} tons at 100% volume, but pigs are filled to 90–95% and never loaded past 190 tons."),
        ("Why not fill a pig to 100%?", "Fluidization, pneumatic expansion (\"fluffing\") and density variances mean the pig is never filled to 100% of its volume. Leave headspace."),
        ("What is the maximum weight in an AlphaPig?", "190 tons. Loading above the recommended range voids all warranties and risks deforming the landing gear, supports and shell."),
        ("How many pigs do I need for 600 tons of cement?", f"About {n600} pigs, sized on the low end of the range so the job is never short of storage. This is an estimate; our team confirms the final sizing with your quote."),
    ]
    body = f"""
<p class="tldr"><strong>Short answer:</strong> a 4,100 ft³ AlphaPig holds about <strong>{per_pig_text('Cement')} of cement</strong>. Lighter powders hold fewer tons; heavy barite reaches the <strong>190-ton weight limit</strong> before the pig is full.</p>

<h2>Tons per pig by material</h2>
{capacity_table()}
{ESTIMATE}

<h2>The formula</h2>
<pre class="formula">tons at full volume = 4,100 ft³ × density (lb/ft³) ÷ 2,000
tons per pig (low)  = min(tons at full volume × 0.90, 190)
tons per pig (high) = min(tons at full volume × 0.95, 190)
pigs needed         = round up (tons on the job ÷ tons per pig, low)</pre>
<p>We size on the low end so the job is never short of storage.</p>

<h2>Worked example: 600 tons of cement</h2>
<p>Cement at 94 lb/ft³ → 4,100 × 94 ÷ 2,000 = {full_c:.1f} tons at 100% volume. At 90–95% that's {low_c:.0f}–{high_c:.0f} tons per pig. 600 ÷ {low_c:.1f} = {600/low_c:.2f} → <strong>{n600} pigs</strong>, or {n600*4100:,} ft³ of storage.</p>
<p>Try your own numbers in the <a href="/#calc">pig calculator</a>.</p>

<h2>Why pigs are never filled to 100%</h2>
<p>Powders fluidize and expand ("fluff") when they're blown in, and bulk density varies from load to load. That's why the AP-4100's recommended working capacity is 170 to 190 US tons, and why we fill to 90–95% of volume.</p>

<h2>Barite and heavy materials</h2>
<p>Barite is dense enough that a pig reaches 190 tons well before it's full. For barite, a <strong>1/4" heavy-duty steel shell</strong> is recommended to handle the density and pneumatic abrasion. Loading above the recommended range voids all warranties.</p>

<h2>Questions</h2>
{faq_html(faqs)}
{cta()}
"""
    ld = [article(path, "How many tons does a 4,100 ft³ storage pig hold?", desc), faq_ld(faqs),
          breadcrumb([("AlphaPigs", "/"), ("Guides", "/guides/"), ("Storage pig capacity", path)])]
    write(path, page(path, title=title, desc=desc, h1="How many tons does a 4,100 ft³ storage pig hold?", eyebrow="Guide · Capacity",
                     lede="Tons per pig for each material, the math behind it, and how to size a job.", body=body, ld=ld))


def build_vs():
    path = "/guides/horizontal-pig-vs-vertical-silo/"
    title = "Horizontal Storage Pig vs. Vertical Silo: Which Fits Your Job? | AlphaPigs"
    desc = "Horizontal storage pigs and vertical silos both store dry bulk. Compare height, setup, moving between jobs and capacity to pick the right one."
    body = f"""
<p class="tldr"><strong>Short answer:</strong> choose a <strong>horizontal pig</strong> when you need low-profile storage you can move from job to job. A <strong>vertical silo</strong> generally suits a fixed location where height isn't a problem and the setup stays put.</p>

<h2>Side by side</h2>
<div class="tbl"><table>
<tr><th></th><th>Horizontal storage pig (AP-4100)</th><th>Vertical silo (general)</th></tr>
<tr><th scope="row">Profile</th><td>Low; fits where overhead clearance is restricted</td><td>Tall; needs vertical clearance</td></tr>
<tr><th scope="row">Setup</th><td>Set on screw-jack legs that adjust to different heights and level the pig where it sits</td><td>Usually a more involved installation that varies by model and site</td></tr>
<tr><th scope="row">Moving between jobs</th><td>Moved empty, escorted by a trailing vehicle</td><td>Generally intended to stay in place longer</td></tr>
<tr><th scope="row">Capacity</th><td>4,100 ft³ per pig; add pigs to add storage</td><td>Varies widely by model</td></tr>
<tr><th scope="row">Loading</th><td>Pneumatic, through four 4" fill lines</td><td>Varies by model</td></tr>
</table></div>
<p class="note">Vertical silo details vary by manufacturer and model; check the specs of any unit you're considering.</p>

<h2>When a horizontal pig makes sense</h2>
<ul class="ticks">
<li>The job moves: well pads, road projects, portable batch plants, turnarounds.</li>
<li>There's an overhead limit: power lines, structures or a canopy.</li>
<li>You want to scale storage up or down by adding or removing pigs.</li>
<li>You run a rental fleet that sends units to many customers.</li>
</ul>

<h2>When to look at a vertical silo</h2>
<ul class="ticks">
<li>Storage stays in one place for a long time.</li>
<li>Height is not a constraint.</li>
<li>The site is already set up for a permanent installation.</li>
</ul>

<h2>Sizing a horizontal setup</h2>
<p>Each AP-4100 holds about {per_pig_text('Cement')} of cement. Use the <a href="/#calc">calculator</a> or the <a href="/guides/storage-pig-capacity/">capacity guide</a> to estimate how many pigs a job needs.</p>
{cta()}
"""
    ld = [article(path, "Horizontal storage pig vs. vertical silo", desc),
          breadcrumb([("AlphaPigs", "/"), ("Guides", "/guides/"), ("Horizontal pig vs. vertical silo", path)])]
    write(path, page(path, title=title, desc=desc, h1="Horizontal storage pig vs. vertical silo", eyebrow="Guide · Comparison",
                     lede="Both keep dry bulk on site. The right one depends on height, how often you move, and how long storage stays put.",
                     body=body, ld=ld))


def build_compare():
    path = "/compare/storage-pig-brands/"
    title = "Comparing Storage Pig Brands: Retesa, EXA, Kraft & AlphaPigs | AlphaPigs"
    desc = "Shopping for a 4,100 ft³ storage pig? The specs to compare across brands like Retesa, EXA, Kraft and AlphaPigs — and the AP-4100's answers."
    checks = [
        ("Capacity and tolerance", "4,100 ft³ (± 3%)"),
        ("Recommended working tonnage", "170 to 190 US tons"),
        ("Maximum load and what overloading does to the warranty", "190 tons max; overloading voids all warranties"),
        ("Shell thickness", "3/16\" steel with internal structural rings; 1/4\" recommended for barite"),
        ("Number and angle of hoppers", "Six (6) 45° hoppers"),
        ("Aeration type — fabric pads or fluidizer plates?", "Standard: Solimar #5055 fluidizer plate at each hopper (30\", 7 silicone disks); 30\" cotton pads on request"),
        ("Discharge piping and valves", "5\" Schedule 40 pipe, 6\" butterfly valve at each hopper"),
        ("Can crews open the valves without crawling under the pig? Is a multi-angle valve extension standard or extra?", "Standard: BTI EasyAccess multi-angle neck extensions (0°–45°)"),
        ("Are heavy-duty valve handles standard or extra?", "Standard: BTI HD Handles"),
        ("Fill lines", "Four (4) 4\" lines with 4\" butterfly valves, two front and two rear"),
        ("Air line and check valves", "Two (2) check valves on the air line, plus a tee for a portable blower"),
        ("Operating and test pressure", "15 PSI operating, 27 PSI test"),
        ("Overall height (clearance)", "13 ft 9 in"),
        ("Landing gear", "Ten (10) screw-type jacks with sand shoes"),
        ("Legs and leveling", "Screw-jack legs that adjust to different heights"),
        ("Delivery", "Delivered to your yard or job site, or pick up in Laredo, TX"),
        ("In stock or built to order?", "Built to order; lead time confirmed with the quote"),
        ("Blower included or extra?", "Optional, quoted separately"),
        ("Custom paint and logo", "Available on request"),
        ("Buy, rent or lease", "Sold factory-direct (no rentals)"),
    ]
    rows = "".join(f"<tr><th scope=\"row\">{escape(a)}</th><td>{escape(b)}</td></tr>" for a, b in checks)
    body = f"""
<p>Retesa, EXA, Kraft, AlphaPigs and other builders all make 4,100 ft³ horizontal storage pigs, and listings often show little more than "4100 cu ft" and "call for price." Two pigs of the same size can differ a lot in how they're built. Ask every seller the same questions, in writing.</p>

<h2>The checklist — with AlphaPigs' answers</h2>
<div class="tbl"><table class="spec"><tr><th>What to ask</th><th>AlphaPigs AP-4100</th></tr>{rows}</table></div>
<p class="note">We only list our own specs here. Other brands' specs vary by model and year, so ask each seller for theirs.</p>

<h2>Questions that save money later</h2>
<ul class="ticks">
<li><strong>What weight does the warranty cover?</strong> A pig rated for 4,100 ft³ of cement can be overloaded with barite long before it looks full.</li>
<li><strong>What's included?</strong> Ask exactly what comes with the unit and what's sold separately. Valve extensions, heavy-duty handles and the aeration system are often where "standard" and "extra" differ.</li>
<li><strong>How is it moved?</strong> An AlphaPig is not designed to transport material and may only be moved empty, escorted by a trailing vehicle.</li>
<li><strong>Who delivers, and to where?</strong> We deliver to your door.</li>
</ul>

<h2>Get the AP-4100 numbers for your job</h2>
<p>See the full <a href="/horizontal-storage-silo/">AP-4100 spec sheet</a>, estimate your count with the <a href="/#calc">calculator</a>, and send us the job for a quote.</p>
<p class="fine">Retesa, EXA and Kraft are names of other manufacturers or sellers. AlphaPigs is not affiliated with them, and their names are used only to identify the products buyers compare.</p>
{cta()}
"""
    ld = [article(path, "Comparing storage pig brands: what to check", desc),
          breadcrumb([("AlphaPigs", "/"), ("Compare storage pig brands", path)])]
    write(path, page(path, title=title, desc=desc, h1="Comparing storage pig brands", eyebrow="Buyer's guide",
                     lede="Same 4,100 ft³ on the listing, different pig underneath. Here's what to ask every seller.",
                     body=body, ld=ld))


INDUSTRIES = {
    "oil-and-gas": dict(
        name="Oil & gas", h1="Storage pigs for oil & gas",
        title="Storage Pigs for Oil & Gas: Well Cement, Barite & Bentonite On Site | AlphaPigs",
        desc="Stage well cement, barite and bentonite at the pad in 4,100 ft³ AlphaPig storage pigs. Capacity by material, barite shell note and quotes.",
        lede="Well cement, barite and bentonite staged at the pad for cementing and drilling crews.",
        mats=["Cement", "Barite", "Bentonite"],
        intro="Cementing and drilling crews can't wait on the next tanker. An AlphaPig keeps well cement, barite and bentonite sealed, dry and ready at the pad, then moves — empty — to the next location.",
        points=["Stage cement ahead of the cement job.", "Keep barite and bentonite on hand for drilling.",
                "Low profile for crowded pads.", "Rental fleets serving operators can stock pigs for repeated moves."],
        extra="<h2>Barite needs the heavier shell</h2><p>Barite is dense enough that a pig reaches the 190-ton weight limit before it is full. A <strong>1/4\" heavy-duty steel shell</strong> is recommended for barite to handle the density and pneumatic abrasion.</p>"),
    "ready-mix-concrete": dict(
        name="Ready-mix & concrete", h1="Storage pigs for ready-mix & concrete",
        title="Cement & Fly Ash Storage Pigs for Ready-Mix and Batch Plants | AlphaPigs",
        desc="Add cement, fly ash and slag capacity to portable or permanent batch plants with 4,100 ft³ AlphaPig storage pigs. Tons per pig and quotes.",
        lede="Extra cement and fly ash capacity for portable and permanent batch plants.",
        mats=["Cement", "Fly ash", "Slag"],
        intro="When a big pour or a busy season outgrows your silos, an AlphaPig adds 4,100 ft³ of storage next to the plant. Keep cement, fly ash or slag on hand so trucks keep rolling between deliveries.",
        points=["Extra capacity for large pours and peak season.", "Stage cementitious materials at portable plants.",
                "Six hoppers and pneumatic discharge for steady flow.", "Add or remove pigs as demand changes."],
        extra=""),
    "soil-stabilization": dict(
        name="Soil stabilization", h1="Storage pigs for soil stabilization",
        title="Lime & Cement Storage Pigs for Soil Stabilization and Road Building | AlphaPigs",
        desc="Keep lime and cement on hand for road building, subgrade work and site prep with 4,100 ft³ AlphaPig storage pigs. Tons per pig and quotes.",
        lede="Lime and cement on hand for road building, subgrade work and site prep.",
        mats=["Lime", "Cement"],
        intro="Stabilization crews move with the project. An AlphaPig keeps lime or cement dry and ready at the work, then moves empty to the next stretch or site.",
        points=["Lime and cement staged where the spreaders load.", "Screw-jack legs level the pig on uneven ground.",
                "Moved empty between project sites.", "Sized by the calculator for your tonnage."],
        extra=""),
}


def build_industries():
    for slug, d in INDUSTRIES.items():
        path = f"/industries/{slug}/"
        pts = "".join(f"<li>{escape(p)}</li>" for p in d["points"])
        body = f"""
<p>{escape(d['intro'])}</p>
<h2>How crews use AlphaPigs</h2>
<ul class="ticks">{pts}</ul>
<h2>Tons per pig</h2>
{capacity_table(d['mats'])}
{ESTIMATE}
<p>Estimate your count with the <a href="/#calc">pig calculator</a> or read <a href="/guides/storage-pig-capacity/">how many tons a pig holds</a>.</p>
{d['extra']}
<h2>Delivered and leveled on site</h2>
<p>We deliver to your yard or job site. The pig stands on screw-jack legs that adjust to different heights, so it can be leveled where it sits.</p>
{SAFETY}
<h2>Buy for your crew or your rental fleet</h2>
<p>AlphaPigs sells the <a href="/horizontal-storage-silo/">AP-4100</a> factory-direct to end users, distributors and rental &amp; leasing companies. Custom paint and your company logo are available on request.</p>
{cta()}
"""
        ld = [{"@type": "WebPage", "name": d["h1"], "description": d["desc"], "url": SITE + path, "publisher": ORG,
               "about": {"@type": "Product", "name": "AlphaPig AP-4100 Horizontal Storage Silo", "url": f"{SITE}/horizontal-storage-silo/"}},
              breadcrumb([("AlphaPigs", "/"), ("Industries", "/guides/"), (d["name"], path)])]
        write(path, page(path, title=d["title"], desc=d["desc"], h1=d["h1"], eyebrow=f"Industries · {d['name']}",
                         lede=escape(d["lede"]), body=body, ld=ld))


def build_hub():
    path = "/guides/"
    title = "Storage Pig Guides: Capacity, Buying & Industries | AlphaPigs"
    desc = "Guides to portable horizontal storage pigs (guppies): what they are, how many tons they hold, pig vs. silo, comparing brands, and uses by industry."
    cards = [
        ("/guides/what-is-a-storage-pig/", "What is a storage pig (guppy)?", "How a portable horizontal silo works, what it stores and who uses one."),
        ("/guides/storage-pig-capacity/", "How many tons does a pig hold?", "Tons per 4,100 ft³ pig by material, the formula and a worked example."),
        ("/guides/horizontal-pig-vs-vertical-silo/", "Horizontal pig vs. vertical silo", "Which fits your job: height, setup and moving between sites."),
        ("/compare/storage-pig-brands/", "Comparing storage pig brands", "The specs to ask every seller for, with the AP-4100's answers."),
        ("/industries/oil-and-gas/", "Oil & gas", "Well cement, barite and bentonite staged at the pad."),
        ("/industries/ready-mix-concrete/", "Ready-mix & concrete", "Extra cement, fly ash and slag capacity at batch plants."),
        ("/industries/soil-stabilization/", "Soil stabilization", "Lime and cement on hand for road building and site prep."),
        ("/horizontal-storage-silo/", "AP-4100 horizontal storage silo", "Full specs, capacity by material, delivery and quotes."),
    ]
    items = "".join(f'<li><a href="{h}"><strong>{escape(t)}</strong><span>{escape(s)}</span></a></li>' for h, t, s in cards)
    body = f'<ul class="cards">{items}</ul>\n{cta()}'
    ld = [{"@type": "CollectionPage", "name": "Storage pig guides", "url": SITE + path, "publisher": ORG,
           "hasPart": [{"@type": "WebPage", "name": t, "url": SITE + h} for h, t, _ in cards]},
          breadcrumb([("AlphaPigs", "/"), ("Guides", path)])]
    write(path, page(path, title=title, desc=desc, h1="Storage pig guides", eyebrow="Guides & industries",
                     lede="Everything buyers ask about portable horizontal storage pigs, in plain language.", body=body, ld=ld, image=None))


def build_es():
    path = "/es/"
    title = "Silos Horizontales Portátiles (Storage Pigs) de 4,100 ft³ en Venta | AlphaPigs"
    desc = "AlphaPigs vende silos horizontales portátiles (storage pigs o guppies) de 4,100 ft³ para cemento, ceniza volante, cal, barita y polvos. Entrega en tu obra."
    faqs = [
        ("¿Qué es un AlphaPig?", "Es un silo horizontal portátil, o \"pig\", que almacena 4,100 pies cúbicos de cemento u otro polvo a granel en la obra. Está hecho de acero de alta resistencia, con sistema de aireación en las tolvas para que el material fluya y un manifold neumático para carga y descarga. Su perfil bajo sirve donde hay poca altura libre."),
        ("¿Es lo mismo que un guppy?", "Sí. Guppy, storage pig y silo horizontal portátil son nombres que usa la industria para el mismo tipo de unidad. El AlphaPig es un storage pig horizontal de 4,100 pies cúbicos."),
        ("¿Qué materiales puede almacenar?", "Cemento Portland, ceniza volante (fly ash), escoria (slag), cal, bentonita, barita, catalizadores y polvos minerales y químicos."),
        ("¿Se puede mover lleno?", "No. El pig no está diseñado para transportar material. Solo puede moverse vacío y escoltado por un vehículo detrás."),
        ("¿Entregan en la obra?", "Sí. Entregamos hasta tu puerta, en tu patio o en la obra, o puedes recogerlo en Laredo, Texas. El pig se apoya en patas de husillo (screw-jack) que se ajustan a distintas alturas, así que se puede nivelar donde quede."),
        ("¿Venden, rentan o arriendan?", "AlphaPigs solo vende, directo de fábrica, a usuarios finales, distribuidores y empresas de renta y arrendamiento. No rentamos ni arrendamos unidades."),
        ("¿Tienen pigs en inventario?", "Cada AlphaPig se fabrica sobre pedido. El tiempo de entrega se confirma con tu cotización."),
        ("¿Venden soplador (blower)?", "Sí, como opción. El soplador se cotiza aparte del pig."),
        ("¿Cuánto cuesta?", "Cotizamos cada pedido. Envía los datos de tu trabajo en el formulario o escribe a sales@alphapigs.com y una persona real te responde en un día hábil."),
        ("¿Puedo pedir pintura especial o el logo de mi empresa?", "Sí. Pídelo en el formulario de cotización y nuestro equipo confirma las opciones con tu cotización."),
    ]
    specs_es = [
        ("Capacidad nominal", "4,100 pies cúbicos (± 3 %)"),
        ("Capacidad de trabajo recomendada", "170 a 190 toneladas cortas (US). Nunca se llena al 100 % del volumen."),
        ("Sobrecarga", "Cargar por encima del rango recomendado anula todas las garantías."),
        ("Casco", "Acero de 3/16\" con anillos estructurales internos; para barita se recomienda casco de 1/4\""),
        ("Presión", "15 PSI de operación; 27 PSI de prueba"),
        ("Medidas", "55 ft de largo · 102 in de ancho · 13 ft 9 in de alto"),
        ("Tolvas", "Seis (6) tolvas cónicas a 45° con brida para válvula mariposa de 6\""),
        ("Aireación", "Placa fluidizadora Solimar #5055 en cada tolva (acero al carbón de 30\" con 7 discos de silicón); almohadillas de algodón de 30\" a solicitud"),
        ("Descarga", "Tubo de acero cédula 40 de 5\" con válvulas mariposa de 6\" en cada tolva"),
        ("Acceso a válvulas", "Extensiones multiángulo BTI EasyAccess (0°–45°): sin meterse debajo del pig y lejos de las líneas de aire caliente (de línea)"),
        ("Manijas", "Manijas BTI HD de uso rudo: gatillo de composite y punta de palanca de acero inoxidable (de línea)"),
        ("Líneas de llenado", "Cuatro (4) de 4\" con válvulas mariposa de 4\": dos al frente y dos atrás"),
        ("Línea de aire", "Línea de acero del lado de la banqueta, dos válvulas check y una T para conectar un soplador portátil"),
        ("Patas", "Diez (10) gatos de husillo con zapatas, ajustables a distintas alturas"),
        ("Eje y suspensión", "Un eje Meritor redondo de 5\", 25,000 lb, vía de 77½\"; dos muelles de 8 hojas"),
        ("Frenos", "Leva S de aire, cámaras 30/30, ajustadores automáticos"),
        ("Rines y llantas", "Cuatro rines de acero 22.5 × 8.25 con llantas radiales 11R22.5 de 14 capas"),
        ("Soplador (blower)", "Opcional, se cotiza aparte del pig"),
        ("Pedido", "Se fabrica sobre pedido; el tiempo de entrega se confirma con la cotización"),
    ]
    spec_rows = "".join(f"<tr><th scope=\"row\">{escape(k)}</th><td>{escape(v)}</td></tr>" for k, v in specs_es)
    mats = [("Cement", "Cemento"), ("Fly ash", "Ceniza volante"), ("Slag", "Escoria"), ("Lime", "Cal"), ("Bentonite", "Bentonita"),
            ("Catalyst", "Catalizador"), ("Barite", "Barita"), ("Other powder", "Otro polvo")]
    mat_opts = "".join(f'<option value="{v}">{escape(l)}</option>' for v, l in mats)
    body = f"""
<h2 id="pig">El AlphaPig AP-4100</h2>
<p>Un storage pig (también llamado <em>guppy</em> o silo horizontal portátil) mantiene el cemento y otros polvos a granel sellados, secos y listos en la obra. Se llena neumáticamente desde una pipa, se descarga cuando lo necesitas y se mueve vacío a la siguiente obra.</p>
<ul class="ticks">
<li><strong>Construcción industrial:</strong> casco de acero estructural reforzado para ciclos de alto volumen.</li>
<li><strong>Fluidización:</strong> aireación en las tolvas para que el polvo fluya y no se apelmace.</li>
<li><strong>Transferencia neumática:</strong> cuatro líneas de llenado y seis tolvas de descarga.</li>
<li><strong>Perfil bajo:</strong> máxima capacidad donde hay poca altura libre.</li>
</ul>

<h2 id="capacidad">Capacidad por material</h2>
{capacity_table(es=True)}
<p class="note">Solo son estimados. Las densidades son valores típicos y cambian con la humedad y la compactación. Los pigs se llenan al 90–95 % del volumen y nunca se cargan con más de 190 toneladas. Nuestro equipo confirma el número final con tu cotización.</p>

<h2>Especificaciones</h2>
<div class="tbl"><table class="spec">{spec_rows}</table></div>
<p class="note"><strong>Seguridad:</strong> el pig no está diseñado para transportar material. Solo puede moverse vacío y escoltado por un vehículo detrás.</p>

<h2>De línea en cada AlphaPig</h2>
<ul class="ticks">
<li><strong>Extensiones multiángulo BTI EasyAccess:</strong> los vástagos de las válvulas se inclinan de 0° a 45°, así que se operan de pie, sin meterse debajo del pig y lejos de las líneas de aire caliente.</li>
<li><strong>Manijas BTI HD:</strong> manijas curvas de uso rudo con gatillo de composite y punta de palanca de acero inoxidable.</li>
<li><strong>Placas fluidizadoras Solimar #5055:</strong> placa de acero al carbón de 30" con 7 discos de silicón en cada tolva, en lugar de cojines de tela. Si prefieres almohadillas de algodón de 30", pídelas en tu cotización.</li>
</ul>

<h2>Vendemos directo de fábrica</h2>
<ul class="ticks">
<li><strong>Usuarios finales:</strong> contratistas, plantas y empresas de servicio.</li>
<li><strong>Distribuidores:</strong> precio para inventario y reventa.</li>
<li><strong>Empresas de renta y arrendamiento:</strong> precio por flotilla.</li>
</ul>
<p>Entregamos hasta tu puerta. No rentamos ni arrendamos unidades.</p>

<h2 id="preguntas">Preguntas frecuentes</h2>
{faq_html(faqs)}

<section class="qf" id="cotizar" aria-labelledby="cotizar-h">
<h2 id="cotizar-h">Cotiza tu pig</h2>
<p>Una persona real te responde en un día hábil. Atendemos en español. También puedes llamar al <a href="tel:{PHONE_TEL}">{PHONE}</a> o escribir a <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<form id="es-quote" action="{MAKE_HOOK}" method="POST">
<input type="hidden" name="Request type" value="End user">
<input type="hidden" name="type" value="Horizontal pig">
<label>Soy
<select name="Customer segment"><option value="End users">Usuario final</option><option value="Distributors">Distribuidor</option><option value="Rental &amp; leasing companies">Empresa de renta o arrendamiento</option></select></label>
<label>Cantidad<input name="qty" type="number" min="1" value="1"></label>
<label>Material<select name="material">{mat_opts}</select></label>
<label>Ubicación de la obra<input name="loc" placeholder="Ciudad, estado"></label>
<label>Nombre<input name="name" required autocomplete="name"></label>
<label>Empresa<input name="company" autocomplete="organization"></label>
<label>Correo<input name="email" type="email" required autocomplete="email"></label>
<label>Teléfono<input name="phone" type="tel" autocomplete="tel"></label>
<label>Pintura especial<select name="Custom paint"><option value="Not requested">No</option><option value="Requested">Sí</option></select></label>
<label>Logo de la empresa<select name="Company logo application"><option value="Not requested">No</option><option value="Requested">Sí</option></select></label>
<label class="full">Solicitudes especiales<textarea name="Special requests" rows="4" placeholder="Cuéntanos del trabajo"></textarea></label>
<p class="full form-error" id="es-error" role="alert" hidden>No pudimos enviar tu solicitud. Intenta de nuevo o escribe a {EMAIL}.</p>
<button class="btn full" type="submit" id="es-submit">Enviar solicitud →</button>
</form>
<div id="es-thanks" hidden tabindex="-1"><h3>¡Gracias!</h3><p>Recibimos tu solicitud. Te llamamos o escribimos en un día hábil con precio y disponibilidad.</p></div>
</section>
"""
    ld = [{"@type": "WebPage", "name": "AlphaPigs en español", "url": SITE + path, "inLanguage": "es", "publisher": ORG,
           "about": {"@type": "Product", "name": "AlphaPig AP-4100 — silo horizontal portátil", "sku": "AP-4100",
                     "brand": {"@type": "Brand", "name": "AlphaPigs"}, "url": f"{SITE}/horizontal-storage-silo/",
                     "image": f"{SITE}/uploads/AlphaPigs-v2.jpg"}},
          faq_ld(faqs)]
    write(path, page(path, title=title, desc=desc, h1="Silos horizontales portátiles de 4,100 ft³", eyebrow="AlphaPigs · En español",
                     lede="Storage pigs (guppies) para cemento, ceniza volante, cal, barita, catalizador y polvos. Vendidos directo de fábrica y entregados en tu obra.",
                     body=body, ld=ld, lang="es", alternates=[("en", "/"), ("es", "/es/"), ("x-default", "/")],
                     image_alt="AlphaPig AP-4100, silo horizontal portátil en una obra"))


if __name__ == "__main__":
    build_product()
    build_what_is()
    build_capacity()
    build_vs()
    build_compare()
    build_industries()
    build_hub()
    build_es()
