"""Generate the English case-study section: hub + one page per domain."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "en" / "case-studies"
V = "20261209b"
BASE = "https://techmaxsolucoes.com.br"

NAV = """    <nav class="nav" style="display:flex" aria-label="Main">
      <a href="/en/">Home</a>
      <a href="/en/case-studies/">Case studies</a>
      <a href="/erpnext-nf-e/">The guide</a>
      <a href="/en/#contact">Contact</a>
    </nav>"""

FOOT = f"""<footer class="site-footer">
  <div class="wrap footer-inner">
    <span>© 2026 Maxwell Morais · Techmax Soluções</span>
    <nav class="footer-links" aria-label="Footer">
      <a href="/en/">Home</a>
      <a href="/en/case-studies/">Case studies</a>
      <a href="/" hreflang="pt-BR" lang="pt-BR">Português</a>
      <a href="/en/#contact">Contact</a>
    </nav>
  </div>
</footer>
<script src="/assets/track.js?v={V}" defer></script>"""

CASES = [
    {
        "slug": "furniture-manufacturing",
        "eyebrow": "Furniture & millwork",
        "h1": "Made-to-order, at scale, without a per-order spreadsheet.",
        "desc": "How ERPNext was shaped for made-to-order furniture manufacturing: configurable production, CAD-linked items and multi-site stock.",
        "standfirst": "Furniture is the hardest erp problem you can mask as a simple business: every order is a project, every project is a BOM, and the customer changes their mind halfway through.",
        "context": "A Brazilian furniture group with roughly R$ 50 million in annual revenue, several production sites and a dealer network. The engagement began in 2011, when ERPNext had no Brazilian localization at all.",
        "sections": [
            ("The problem", [
                "Off-the-shelf ERPs treat a sales order as a list of catalog items with a price. In made-to-order furniture, the order is a specification: dimensions, finishes, hardware, delivery constraints. The catalog item is only the starting point.",
                "The workaround is familiar — a spreadsheet per order, a folder per customer, and a production team that decodes the spreadsheet every morning. It holds at ten orders a week and collapses at forty.",
            ]),
            ("What I built", [
                "Production modeled as configurable rather than fixed: each order generates its own bill of materials from a parameter set, and the factory floor sees a work order, not a document.",
                "Items linked to the CAD output, so the drawing, the BOM and the invoice describe the same object. Stock split across plants with transfer rules, so availability is answered by the system rather than by a phone call.",
            ]),
            ("Why it held", [
                "The system did not try to be clever about furniture. It gave the operator a place to express each decision — dimension, finish, hardware — and kept the consequences consistent downstream.",
                "The same pattern later supported a luxury furniture e-commerce operation in New York and a Canadian millwork manufacturer integrating toward Industry 4.0. Different countries, same shape of problem.",
            ]),
            ("Outcome", [
                "The platform ran continuously for over a decade, across production, stock, invoicing and the dealer channel — the first Brazilian ERPNext deployment, back when that meant writing the localization rather than configuring it.",
            ]),
        ],
    },
    {
        "slug": "pharmaceutical-distribution",
        "eyebrow": "Pharmaceutical distribution",
        "h1": "When the batch is the document.",
        "desc": "Pharmaceutical distribution on ERPNext: batch and expiry control, traceability, returns and pricing across a regulated supply chain.",
        "standfirst": "In pharma distribution, the item is not the product. The batch is. Everything else — price, availability, return, credit — hangs off it.",
        "context": "A pharmaceutical distributor operating across the Andean region, handling thousands of SKUs and a regulated customer base of pharmacies, clinics and hospitals.",
        "sections": [
            ("The problem", [
                "Generic inventory tracks quantity per item. A distributor needs quantity per batch, with expiry, supplier, invoice reference and a chain of custody that survives an audit.",
                "Returns make it harder: a returned box must go back to the exact batch, be re-inspected, and either re-enter stock or be destroyed with a record. Without that, the balance is a number nobody trusts.",
            ]),
            ("What I built", [
                "Batch and expiry as first-class fields on every movement, not as a note. Pricing tiers per customer segment, with the negotiated price stored where the transaction reads it.",
                "Returns modeled as a flow of their own: inspection, disposition and a document trail that links the return to the original supply.",
            ]),
            ("Why it held", [
                "The model followed the regulation instead of the invoice. Once batch, expiry and custody exist as data, the reports required by regulators are a query — not a project.",
                "The engagement was eventually discontinued for business reasons on the client side. The learning did not leave: regulated flows are the same shape in biotech, calibration and food.",
            ]),
            ("Outcome", [
                "The distributor ran its core operations on the system for three years, with auditable batch-level traceability — and the pattern carried into later life-sciences work.",
            ]),
        ],
    },
    {
        "slug": "telecommunications",
        "eyebrow": "Telecommunications",
        "h1": "One event, two hundred and fifty systems.",
        "desc": "Telecom operations on ERPNext: 10,000 daily transactions, 250 integrated services, SAP replaced without downtime.",
        "standfirst": "A telco is not a company with an ERP. It is a set of billing events wearing a company as a costume.",
        "context": "A Central American telecommunications operator with a diverse service portfolio and a legacy SAP landscape that had become a constraint rather than a platform.",
        "sections": [
            ("The problem", [
                "Billing, provisioning, collections and customer records lived in systems that agreed with each other only after a nightly reconciliation. Every new service meant a new integration and a new month of work.",
                "Replacing SAP is not a migration; it is a change of nervous system. The risk is not losing data — it is losing the operational continuity while the data moves.",
            ]),
            ("What I built", [
                "The core of the operation on ERPNext: customer records, subscriptions, recurring billing and collections, with the transaction volume handled through batched processing.",
                "Two hundred and fifty connected services, each with a contract and a failure mode. Where a service is unavailable, the operation degrades with a record instead of stopping.",
            ]),
            ("Why it held", [
                "The integration layer was treated as part of the product, not as glue. Every service has an owner, a retry policy and an alert.",
                "Ten thousand transactions a day is a volume that punishes shortcuts. The design kept the hot path small and pushed reporting out of it.",
            ]),
            ("Outcome", [
                "SAP replaced, continuous production since 2014, and a decade of service launches on the same foundation — without a single planned downtime for the migration.",
            ]),
        ],
    },
    {
        "slug": "logistics",
        "eyebrow": "Logistics & freight",
        "h1": "The freight bill is the product.",
        "desc": "Logistics on ERPNext: rate engines, accessorial charges, invoice reconciliation and integrations for a US freight forwarder.",
        "standfirst": "A freight company sells a price that depends on weight, lane, accessorials and the day. Get the invoice wrong once and the customer audits you.",
        "context": "A Miami-based freight forwarder, small when the engagement started and growing quickly through a period of expansion.",
        "sections": [
            ("The problem", [
                "Billing was assembled by hand from rates, surcharges and exceptions, then reconciled against carrier invoices. Each error was a margin leak or a customer dispute.",
                "The operation needed a system that could hold the rate logic as data and produce a defensible invoice — not a spreadsheet with a macro.",
            ]),
            ("What I built", [
                "A rate structure modeled per lane and service, with accessorial charges applied by rule and exceptions stored where they can be audited.",
                "Document generation and integrations so the invoice, the operations record and the customer statement describe the same shipment.",
            ]),
            ("Why it held", [
                "Rates change constantly, so the engine reads rules rather than code. Adding a surcharge became a configuration task, not a release.",
                "The invoice became explainable: each line traces to a rule, which is what makes a dispute a conversation instead of a write-off.",
            ]),
            ("Outcome", [
                "The client grew from a small forwarder into a funded operation during the engagement, with billing and operations on the same system.",
            ]),
        ],
    },
    {
        "slug": "public-sector",
        "eyebrow": "Public sector",
        "h1": "Forty thousand users, migrated off Microsoft Dynamics NAV.",
        "desc": "A US state correctional industries organization on ERPNext: 40,000 active users, manufacturing, retail and services in one system.",
        "standfirst": "Public-sector migrations are judged on the day after cutover. If the floor cannot work, the project failed regardless of the architecture.",
        "context": "A U.S. state correctional industries organization with roughly 40,000 active users, running manufacturing workshops, retail outlets and services for a state agency.",
        "sections": [
            ("The problem", [
                "The organization ran on Microsoft Dynamics NAV, with customizations accumulated over years and knowledge concentrated in a few people. Reporting was slow and access control was coarse.",
                "The user base is the hard part: forty thousand people with different roles, most of them occasional users who cannot absorb training.",
            ]),
            ("What I built", [
                "A migration that preserved working practices while replacing the foundation: roles and permissions modeled per function, custom applications for the workshops and retail points.",
                "Reporting built on the operational data instead of a nightly extract, so a manager can answer a question in the morning.",
            ]),
            ("Why it held", [
                "The migration was staged by function, not by module. Each workshop cut over with its own validation, and the old system stayed readable until the new one proved itself.",
                "Public-sector constraints — procurement, audits, accessibility — were treated as requirements from the first design, not as late blockers.",
            ]),
            ("Outcome", [
                "NAV retired, forty thousand users on ERPNext, and a multi-year relationship that kept the same platform in production while the organization changed processes around it.",
            ]),
        ],
    },
    {
        "slug": "life-sciences",
        "eyebrow": "Life sciences & instrumentation",
        "h1": "Serialized, exported, regulated — and still one database.",
        "desc": "Scientific instruments and biotech on ERPNext: serialization, export documentation, quality records and regulatory traceability.",
        "standfirst": "A scientific instrument is sold once, serviced for a decade, calibrated yearly and exported to three continents. The ERP has to remember all of it.",
        "context": "A Canadian manufacturer of scientific equipment and a Brazilian biotech company testing pathogens — different products, the same regulatory gravity.",
        "sections": [
            ("The problem", [
                "Instrumentation sellers need serial-level history: which unit went to which customer, with which firmware, under which calibration cycle. Export adds documents and rules by destination.",
                "Biotech adds its own layer: test records, chain of custody and the traceability an accreditation body expects to see.",
            ]),
            ("What I built", [
                "Serialized items with service history attached to the unit rather than the order, so a support call starts with the machine, not a guess.",
                "Export documentation generated from the same record that produced the invoice, and quality records linked to the batch or the test run.",
            ]),
            ("Why it held", [
                "The regulated record and the commercial record were never allowed to diverge — one record, two views.",
                "For the biotech operation, the system was deliberately kept lean: fewer forms, fewer fields, but every field meaningful to the auditor.",
            ]),
            ("Outcome", [
                "Both organizations moved from manual, document-heavy operations to a digital core — one through a decade-long supplier relationship, the other through a lean, compliance-first build.",
            ]),
        ],
    },
]

HUB_INTRO = """<p>
        Six sectors, one pattern: the operational and fiscal layer is not a module bolted onto the ERP.
        It is where the business actually happens — and where most implementations fail.
      </p>
      <p>
        Each case below is a real engagement. Client names are withheld; the segment, the constraint and
        what was built are not.
      </p>"""


def page(slug, title, desc, body, h1, eyebrow):
    canonical = f"{BASE}/en/case-studies/{slug}/" if slug else f"{BASE}/en/case-studies/"
    schema = f'{{"@context":"https://schema.org","@type":"Article","headline":"{h1}","description":"{desc}","author":{{"@type":"Person","name":"Maxwell Morais","url":"{BASE}/"}},"publisher":{{"@type":"Organization","name":"Techmax Soluções"}},"mainEntityOfPage":"{canonical}","inLanguage":"en"}}'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/styles.css?v={V}">
<meta name="umami-website-id" content="__UMAMI_ID__">
<meta name="umami-src" content="__UMAMI_SRC__">
<meta property="og:type" content="article">
<meta property="og:title" content="{h1}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://techmaxsolucoes.com.br/assets/img/og-cases.jpg?v=1">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{schema}</script>
</head>
<body>
<a class="skip" href="#conteudo">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/en/">
      <span class="mark" aria-hidden="true">MM</span>
      <span class="word">Maxwell Morais<small>Techmax · ERPNext Brazil</small></span>
    </a>
{NAV}
  </div>
</header>

<main id="conteudo">
  <article class="post">
    <div class="wrap">
      <div class="post-head">
        <a class="back" href="/en/case-studies/">← Case studies</a>
        <p class="eyebrow">{eyebrow}</p>
        <h1>{h1}</h1>
        <p class="standfirst">{body['standfirst']}</p>
        <div class="post-meta"><span>Maxwell Morais</span><span>Techmax Soluções</span></div>
      </div>
      <div class="post-body">
        <p>{body['context']}</p>
        {''.join(f"<h2>{h}</h2>" + ''.join(f"<p>{p}</p>" for p in ps) for h, ps in body['sections'])}
        <div class="post-cta">
          <div>
            <h2>Same shape of problem?</h2>
            <p>A 30-minute call to see whether the diagnosis fits, and what the first week would look like.</p>
          </div>
          <a class="btn" href="https://wa.me/5511947248832?text=Hi%20Maxwell%2C%20I%20read%20the%20{slug.replace('-', '%20')}%20case%20study." target="_blank" rel="noopener">Book a call</a>
        </div>
      </div>
    </div>
  </article>
</main>

{FOOT}
</body>
</html>
"""


HUB_STYLE = """<style>
  .cs{display:grid;grid-template-columns:1fr 1fr;gap:0;border-top:1px solid var(--line);margin-top:30px}
  .cs-card{display:block;padding:26px 28px;border-bottom:1px solid var(--line);text-decoration:none;color:inherit}
  .cs-card:nth-child(odd){border-right:1px solid var(--line)}
  .cs-card:hover{background:var(--paper-soft)}
  .cs-kicker{font-family:var(--mono);font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
  .cs-card h3{font-family:var(--display);font-weight:400;font-size:22px;color:var(--forest);margin:8px 0;line-height:1.3}
  .cs-card p{font-size:14px;color:var(--muted);margin:0 0 12px}
  .cs-more{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--forest)}
  @media(max-width:760px){.cs{grid-template-columns:1fr}.cs-card:nth-child(odd){border-right:0}}
</style>"""

# Hand-built flagship pages — never overwritten by this generator.
FLAGSHIP = {"telecommunications", "public-sector"}


def hub():
    ordered = sorted(CASES, key=lambda c: c["slug"] not in FLAGSHIP)
    cards = "\n".join(
        f"""        <a class="cs-card{' flagship' if c['slug'] in FLAGSHIP else ''}" href="/en/case-studies/{c['slug']}/">
          <span class="cs-kicker">{c['eyebrow']}{' · flagship' if c['slug'] in FLAGSHIP else ''}</span>
          <h3>{c['h1']}</h3>
          <p>{c['standfirst']}</p>
          <span class="cs-more">Read the case →</span>
        </a>"""
        for c in ordered
    )
    body = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Case studies — ERPNext in regulated, multi-site operations</title>
<meta name="description" content="Six sectors, anonymized: furniture manufacturing, pharmaceutical distribution, telecom, logistics, public sector and life sciences on ERPNext.">
<link rel="canonical" href="{BASE}/en/case-studies/">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/styles.css?v={V}">
<meta name="umami-website-id" content="__UMAMI_ID__">
<meta name="umami-src" content="__UMAMI_SRC__">
<meta property="og:type" content="website">
<meta property="og:title" content="Case studies — ERPNext in regulated, multi-site operations">
<meta property="og:url" content="{BASE}/en/case-studies/">
{HUB_STYLE}
</head>
<body>
<a class="skip" href="#conteudo">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/en/">
      <span class="mark" aria-hidden="true">MM</span>
      <span class="word">Maxwell Morais<small>Techmax · ERPNext Brazil</small></span>
    </a>
{NAV}
  </div>
</header>

<main id="conteudo">
  <section class="post" style="padding-bottom:10px">
    <div class="wrap">
      <div class="post-head">
        <p class="eyebrow">Case studies</p>
        <h1>Six sectors. One pattern.</h1>
        {HUB_INTRO}
      </div>
    </div>
  </section>
  <section class="post" style="padding-top:0">
    <div class="wrap">
      <div class="cs">
{cards}
      </div>
    </div>
  </section>
</main>

{FOOT}
</body>
</html>
"""
    (OUT / "index.html").write_text(body, encoding="utf-8")
    print("wrote hub")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    hub()
    for c in CASES:
        if c["slug"] in FLAGSHIP:
            print("skip (hand-built):", c["slug"])
            continue
        d = OUT / c["slug"]
        d.mkdir(parents=True, exist_ok=True)
        html = page(
            c["slug"],
            f"{c['h1']} — Techmax",
            c["desc"],
            c,
            c["h1"],
            c["eyebrow"],
        )
        (d / "index.html").write_text(html, encoding="utf-8")
        print("wrote", c["slug"])


if __name__ == "__main__":
    main()
