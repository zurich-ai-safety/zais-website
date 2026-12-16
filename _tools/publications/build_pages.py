"""Build the ZAIS publications pages from the PDF template's Markdown.

Usage (from anywhere): python3 _tools/publications/build_pages.py
Reads pdf-template/src/trust-but-verify.md, -de.md and -fr.md and the PDFs in
assets/pdf/, and writes publications/index.html and
publications/trust-but-verify/[de/|fr/]index.html.
Header, mobile menu and footer are copied from research/index.html so they stay
identical to the rest of the site (and stay English, marked lang="en").
Optional arguments: <repo> <markdown folder>.
"""
import html
import re
import subprocess
import unicodedata
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
repo = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1]
kit_src = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "pdf-template/src"

SITE = "https://zurich.aisafety.ch"
PAGE = "/publications/trust-but-verify/"
IMG = "/assets/img/publications"
VERSION = "20261215"

PDF_DIR = "/assets/pdf"


def pdf_info(code: str) -> tuple[str, int, float]:
    """URL, page count and size in MB of the language's PDF in the repo."""
    url = f"{PDF_DIR}/zais-trust-but-verify-{code}.pdf"
    path = repo / url.lstrip("/")
    info = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True, check=True).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    return url, pages, path.stat().st_size / 1_000_000


# Languages of the publication, in picker order.
LANGS = [
    {"code": "en", "name": "English", "md": "trust-but-verify.md", "page": PAGE},
    {"code": "de", "name": "Deutsch", "md": "trust-but-verify-de.md", "page": PAGE + "de/"},
    {"code": "fr", "name": "Français", "md": "trust-but-verify-fr.md", "page": PAGE + "fr/"},
]
for _l in LANGS:
    _l["pdf"], _l["pages"], _l["mb"] = pdf_info(_l["code"])

# Interface text per language. Draft German and French, to be checked.
UI = {
    "en": {
        "skip": "Skip to content", "contents": "Contents", "download": "Download PDF",
        "langs": "Language of this publication",
        "policy_h": "Our policy work",
        "policy_1": "Zurich AI Safety brings research on the risks of advanced AI to the people who shape policy in Switzerland and internationally.",
        "road": " This summary comes from an official Road to Geneva event ahead of the Geneva AI Summit in June 2027.",
        "policy_2": "Interested in working with us on policy, as a partner or by joining? Tell us briefly who you are and what you have in mind.",
        "pdf_size": "PDF, {pages} pages, {mb} MB", "dec": ".",
        "back_pubs": "Back to ZAIS publications",
        "back_cite": "Back to citation {n} in the text",
    },
    "de": {
        "skip": "Zum Inhalt springen", "contents": "Inhalt", "download": "PDF herunterladen",
        "langs": "Sprache dieser Publikation",
        "policy_h": "Unsere Policy-Arbeit",
        "policy_1": "Zurich AI Safety bringt Forschung zu den Risiken fortgeschrittener KI zu den Menschen, die in der Schweiz und international Politik gestalten.",
        "road": " Diese Zusammenfassung stammt von einem offiziellen Road-to-Geneva-Anlass im Vorfeld des Geneva AI Summit vom Juni 2027.",
        "policy_2": "Möchten Sie mit uns in der Policy-Arbeit zusammenarbeiten, als Partnerorganisation oder im Team? Schreiben Sie uns kurz, wer Sie sind und was Sie vorhaben.",
        "pdf_size": "PDF, {pages} Seiten, {mb} MB", "dec": ",",
        "back_pubs": "Zurück zu den ZAIS-Publikationen",
        "back_cite": "Zurück zur Quellenangabe {n} im Text",
    },
    "fr": {
        "skip": "Aller au contenu", "contents": "Sommaire", "download": "Télécharger le PDF",
        "langs": "Langue de cette publication",
        "policy_h": "Notre travail de politique publique",
        "policy_1": "Zurich AI Safety met la recherche sur les risques de l’IA avancée à la disposition des personnes qui façonnent les politiques publiques en Suisse et à l’international.",
        "road": " Ce résumé est issu d’un événement officiel de la Road to Geneva, en amont du Sommet de Genève sur l’IA de juin 2027.",
        "policy_2": "Vous souhaitez travailler avec nous sur des questions de politique publique, comme partenaire ou en rejoignant l’équipe\u202f? Dites-nous brièvement qui vous êtes et ce que vous avez en tête.",
        "pdf_size": "PDF, {pages} pages, {mb} Mo", "dec": ",",
        "back_pubs": "Retour aux publications de ZAIS",
        "back_cite": "Retour à l’appel de note {n} dans le texte",
    },
}


def pdf_size(code: str, ui: dict) -> str:
    lang = next(l for l in LANGS if l["code"] == code)
    return ui["pdf_size"].format(pages=lang["pages"], mb=f"{lang['mb']:.1f}".replace(".", ui["dec"]))

# Policy enquiries go to the general inbox until policy@aisafety.ch exists.
POLICY_FORM = "mailto:zurich@aisafety.ch?subject=Policy%20work"

SUMMARY = ("A summary of our roundtable on how international AI agreements could be verified, "
           "with four recommendations for Switzerland ahead of the Geneva AI Summit.")


# ---------------------------------------------------------------- Markdown

def front_matter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[m.end():]


def nb_hyphens(text: str) -> str:
    """Non-breaking hyphens in compounds, as the kit's build.py does (text only, not tags or URLs)."""
    def word(m: re.Match) -> str:
        w = m.group(0)
        return w if "/" in w or "@" in w else re.sub(r"(?<=\w)-(?=\w)", "‑", w)
    return "".join(seg if seg.startswith("<") else re.sub(r"\S+", word, seg)
                   for seg in re.split(r"(<[^>]+>)", text))


cite_seen: dict[str, int] = {}
first_cite: dict[str, str] = {}


def cite_id(prefix: str, n: str) -> str:
    key = f"{prefix}{n}"
    count = cite_seen.get(key, 0)
    cite_seen[key] = count + 1
    cid = f"{prefix}cite-{n}" + ("" if count == 0 else chr(ord("a") + count))
    first_cite.setdefault(key, cid)
    return cid


def sup(prefix: str, target: str, numbers: list[str]) -> str:
    links = ", ".join(f'<a href="#{target}{n}" id="{cite_id(prefix, n)}">{n}</a>' for n in numbers)
    return f'<sup class="zp-cite">{links}</sup>'


def inline(text: str) -> str:
    text = re.sub(r"&(?![a-zA-Z]+;|#\d+;)", "&amp;", text)
    text = re.sub(r"\*(.+?)\*", r'<span class="we-note">\1</span>', text)
    text = re.sub(r"\s?\[a([\d,]+)\]",
                  lambda m: sup("annex-", "annex-src-", m.group(1).split(",")), text)
    text = re.sub(r"\s?((?:\[\d+\]\s?)*\[\d+\])",
                  lambda m: sup("", "ref-", re.findall(r"\d+", m.group(1))), text)
    text = re.sub(r'<a href="(https?://[^"]+)">',
                  r'<a href="\1" target="_blank" rel="noopener noreferrer" data-hv="hv13">', text)
    return nb_hyphens(text)


def slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[’']", "", text.lower())
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def heading(line: str) -> tuple[int, str, str, str]:
    m = re.match(r"(#+)\s+(.*?)\s*(\{:\s*(.*?)\s*\})?$", line)
    level, text, attrs = len(m.group(1)), m.group(2), m.group(4) or ""
    return level, text, attrs, slug(text)


SECTION_IDS = ["key-points", "context", "summary-of-the-roundtable", "conclusions", "references", "annex"]


def convert(body: str, h3_ids: list[str] | None = None) -> list[dict]:
    """Return sections: {'id','title','attrs','html'} for each h2.
    h3_ids, from the English text, gives subheadings the same anchors in every language."""
    sections: list[dict] = []
    h3_count = 0
    blocks = [b.strip() for b in re.split(r"\n\s*\n", body) if b.strip()]
    refs_open = False
    for block in blocks:
        if block.startswith("## "):
            _, text, attrs, hid = heading(block)
            hid = SECTION_IDS[len(sections)]
            sections.append({"id": hid, "title": text, "attrs": attrs, "html": []})
            continue
        out = sections[-1]["html"]
        if block.startswith("### "):
            _, text, attrs, hid = heading(block)
            if "annex-sources" in attrs:
                hid = "annex-sources"
            elif h3_ids is not None:
                hid = h3_ids[h3_count]
                h3_count += 1
            out.append(f'<h3 id="{hid}">{nb_hyphens(html.escape(text, quote=False))}</h3>')
        elif block.startswith('<div class="refs"'):
            refs_open = True
            out.append('<ol class="zp-refs">')
        elif block == "</div>":
            refs_open = False
            out.append("</ol>")
        elif refs_open:
            m = re.match(r'<p class="ref-item"(?: id="a-ref-\d+")?><span class="rn">(\d+)</span>(.*)</p>$', block, re.S)
            n, rest = m.group(1), m.group(2)
            annex = sections[-1]["id"] == "annex"
            out.append(("annex", n, rest) if annex else ("main", n, rest))
        elif block.startswith("- "):
            items = [inline(i[2:].strip()) for i in block.split("\n")]
            out.append('<ul class="zp-dash">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
        elif block.startswith('<p class="annex-meta">'):
            inner = block[len('<p class="annex-meta">'):-len("</p>")]
            out.append(f'<p class="zp-blue">{inline(inner)}</p>'.replace(
                '<a href="mailto:', '<a data-hv="hv13" href="mailto:'))
        else:
            out.append(f"<p>{inline(block)}</p>")
    return sections


def render_refs(sections: list[dict], back_label: str) -> None:
    """Ref entries are rendered last, once every citation id is known."""
    for sec in sections:
        rendered = []
        for item in sec["html"]:
            if isinstance(item, tuple):
                kind, n, rest = item
                rid = f"annex-src-{n}" if kind == "annex" else f"ref-{n}"
                key = f"annex-{n}" if kind == "annex" else n
                back = (f' <a class="zp-back" href="#{first_cite[key]}" aria-label="{back_label.format(n=n)}">&#8593;</a>'
                        if key in first_cite else "")
                body = re.sub(r"&(?![a-zA-Z]+;|#\d+;)", "&amp;", rest)
                body = re.sub(r'<a href="(https?://[^"]+)">',
                              r'<a href="\1" target="_blank" rel="noopener noreferrer" data-hv="hv13">', body)
                rendered.append(f'<li id="{rid}"><span class="zp-rn">{n}</span><span>{nb_hyphens(body)}{back}</span></li>')
            else:
                rendered.append(item)
        sec["html"] = "\n".join(rendered)


# ---------------------------------------------------------------- Site chrome

research = (repo / "research/index.html").read_text(encoding="utf-8")
chrome_head = research[research.index('  <header class="site-header"'):research.index("<main ")]
chrome_foot = research[research.index('<footer data-screen-label="Footer"'):research.index("</footer>") + len("</footer>")]
fonts = re.search(r'<link href="https://fonts.googleapis.com/css2[^>]+>', research).group(0)

STYLE = """
<style>
  .zp { --db:#020522; --zb:#2246BA; background:#FFFFFF; color:var(--db); }
  .zp-col { max-width:80rem; margin:0 auto; padding:0 clamp(1.25rem,4vw,2.5rem); }
  .zp-col > * { max-width:680px; }
  .zp-hero .zp-col > * { max-width:none; }
  .zp-label { font-family:'Inter',sans-serif; font-weight:600; font-size:11px; letter-spacing:0.16em; text-transform:uppercase; }

  /* Art: soft crops of the website's set C gradients, as on the PDF cover. */
  .zp-art { position:absolute; inset:0; z-index:0; overflow:hidden; background:#1B37A8; }
  .zp-art > span { position:absolute; inset:-4%; background-size:cover; background-position:50% 50%; }
  .zp-art > span + span { opacity:0; }
  .zp-art::after { content:""; position:absolute; inset:0; background:
      linear-gradient(180deg, rgba(2,5,34,0.38) 0, rgba(2,5,34,0) 150px),
      radial-gradient(60% 75% at 32% 62%, rgba(2,5,34,0.50) 0%, rgba(2,5,34,0.22) 55%, rgba(2,5,34,0) 85%); }
  @media (prefers-reduced-motion: no-preference) {
    .zp-art > span { animation:zp-drift 38s ease-in-out infinite alternate; }
    .zp-art > span + span { animation:zp-fade 56s ease-in-out infinite, zp-drift 38s ease-in-out infinite alternate; }
    .zp-art > span:nth-child(3) { animation-delay:-14s, -9s; }
    .zp-art > span:nth-child(4) { animation-delay:-28s, -19s; }
    .zp-art > span:nth-child(5) { animation-delay:-42s, -28s; }
  }
  @keyframes zp-fade { 0%{opacity:0} 14%{opacity:1} 27%{opacity:1} 41%{opacity:0} 100%{opacity:0} }
  @keyframes zp-drift { from{transform:scale(1) translate(0,0)} to{transform:scale(1.07) translate(-1.5%,1%)} }

  .zp-hero { position:relative; isolation:isolate; overflow:hidden; color:#FFFFFF; }
  .zp-hero__in { position:relative; z-index:1; padding-top:calc(80px + clamp(3.5rem,8vw,7rem)); padding-bottom:clamp(3.5rem,7vw,6rem); }
  .zp-hero h1 { font-family:'Geist',sans-serif; font-weight:600; font-size:clamp(38px,5.2vw,72px); line-height:1.04; letter-spacing:-0.025em; margin:20px 0 18px; }
  .zp-hero .zp-sub { font-family:'Geist',sans-serif; font-weight:300; font-size:clamp(19px,2vw,28px); line-height:1.3; margin:0; max-width:min(1000px,100%) !important; }
  /* Overview hero: same height as the reading page and Member research. */
  .zp-hero--short { display:flex; flex-direction:column; justify-content:center; min-height:610px; box-sizing:border-box; }
  .zp-hero--short .zp-hero__in { width:100%; box-sizing:border-box; }
  @media (max-width:720px) { .zp-hero--short { min-height:520px; } }
  .zp-hero .zp-lede { font-family:'Inter',sans-serif; font-size:18px; line-height:1.6; margin:0; max-width:640px; }
  .zp-hero__meta { display:flex; flex-wrap:wrap; gap:10px 28px; }
  .zp-hero__foot { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:24px 40px; margin-top:clamp(40px,7.6vw,120px); }
  .zp-hero__actions { display:flex; flex-wrap:wrap; align-items:center; gap:16px 22px; }
  .zp-hero__actions .zp-langs, .zp-hero__actions .zp-dl { margin-top:0; }
  @media (max-width:900px) { .zp-hero__foot { flex-direction:column; align-items:flex-start; margin-top:32px; } .zp-hero__actions { flex-direction:column; align-items:flex-start; } }
  .zp-langs { display:flex; flex-wrap:wrap; gap:6px; margin-top:28px; font-family:'Inter',sans-serif; font-size:14px; }
  .zp-lang { display:inline-flex; align-items:center; padding:7px 14px; border-radius:100px; color:#FFFFFF; }
  .zp-lang[aria-current] { background:#FFFFFF; color:var(--db); font-weight:600; }
  .zp-lang[aria-disabled] { cursor:default; }
  .zp-dl { display:flex; flex-wrap:wrap; align-items:center; gap:12px 18px; margin-top:16px; }
  .zp-btn { display:inline-flex; align-items:center; padding:14px 28px; border:1.5px dashed rgba(255,255,255,0.85); border-radius:100px; background:transparent; color:#FFFFFF; font-family:'Inter',sans-serif; font-size:15px; font-weight:400; white-space:nowrap; transition:background-color 0.2s ease, color 0.2s ease, transform 0.2s ease; }
  .zp-btn--off { cursor:default; }
  .zp-note { font-family:'Inter',sans-serif; font-size:13px; }

  /* Reading column */
  .zp-body { font-family:'Inter',sans-serif; font-variant-numeric:tabular-nums; }
  .zp-sec { position:relative; padding:clamp(48px,6vw,80px) 0 0; }
  .zp-sec:first-child { padding-top:clamp(56px,7vw,96px); }
  .zp-sec:last-child { padding-bottom:clamp(64px,8vw,104px); }
  .zp-read { max-width:80rem; margin:0 auto; padding:clamp(56px,7vw,96px) clamp(1.25rem,4vw,2.5rem) clamp(64px,8vw,104px); display:grid; grid-template-columns:minmax(0,680px) minmax(0,1fr); column-gap:clamp(48px,6vw,112px); }
  .zp-read > div { max-width:680px; min-width:0; }
  .zp-read .zp-sec { padding:clamp(48px,6vw,80px) 0 0; }
  .zp-read .zp-sec:first-child { padding-top:0; }
  .zp-toc { align-self:start; justify-self:start; margin-left:clamp(0px,4vw,56px); position:sticky; top:112px; width:min(100%,260px); }
  .zp-toc .zp-label { margin-bottom:14px; }
  .zp-toc ol { list-style:none; margin:0; padding:0; }
  .zp-body .zp-toc li { font-size:14px; line-height:1.45; text-align:left; hyphens:manual; -webkit-hyphens:manual; }
  .zp-body .zp-toc a { display:block; padding:5px 0; color:var(--db); text-decoration:none; }
  .zp-body .zp-toc ol ol a { padding-left:14px; font-size:13.5px; }
  .zp-body .zp-toc a[aria-current] { color:var(--zb); font-weight:600; }
  @media (max-width:1100px) { .zp-read { grid-template-columns:minmax(0,1fr); } .zp-toc { display:none; } }
  .zp-body p, .zp-body li { font-size:17px; line-height:1.7; text-align:justify; hyphens:auto; -webkit-hyphens:auto; }
  .zp-body p { margin:0 0 1.05em; }
  .zp-body h2 { font-family:'Geist',sans-serif; font-weight:600; font-size:clamp(24px,2.4vw,30px); line-height:1.2; letter-spacing:-0.01em; margin:0 0 0.9em; scroll-margin-top:88px; }
  .zp-body h3 { font-family:'Geist',sans-serif; font-weight:600; font-size:clamp(19px,1.8vw,22px); line-height:1.3; margin:1.7em 0 0.6em; scroll-margin-top:88px; }
  .zp-body h2 + h3 { margin-top:0.4em; }
  .zp-byline { font-weight:600; }
  .zp-body .zp-blue, .zp-body .we-note { color:var(--zb); }
  .zp-body p.zp-small { font-size:15px; line-height:1.6; }
  .zp-body a { color:var(--zb); text-decoration:underline; text-decoration-thickness:1px; text-decoration-color:rgba(34,70,186,0.4); text-underline-offset:3px; }
  .zp-cite { font-size:0.68em; line-height:0; vertical-align:0.62em; margin-left:0.08em; }
  .zp-body .zp-cite a { text-decoration:none; scroll-margin-top:120px; }
  .zp-dash { list-style:none; margin:0 0 1em; padding:0; }
  .zp-dash li { position:relative; padding-left:24px; margin-bottom:0.7em; }
  .zp-dash li::before { content:""; position:absolute; left:0; top:0.85em; width:8px; height:2px; background:var(--zb); }
  .zp-refs { list-style:none; margin:0; padding:0; }
  .zp-refs li { display:grid; grid-template-columns:2.4em 1fr; font-size:14.5px; line-height:1.6; text-align:left; hyphens:manual; margin-bottom:0.75em; scroll-margin-top:100px; overflow-wrap:anywhere; }
  .zp-rn { color:var(--zb); }
  .zp-body a.zp-back { text-decoration:none; margin-left:0.3em; }

  @media (max-width:720px) {
    .zp-body p, .zp-body li { text-align:left; font-size:16px; line-height:1.65; }
    .zp-body p.zp-small { font-size:14.5px; }
    .zp-body h2 { font-size:22px; }
    .zp-body h3 { font-size:18px; }
    .zp-body .zp-refs li { font-size:13.5px; }
  }

  /* Closing band, like the PDF's back cover */
  .zp-close { position:relative; isolation:isolate; overflow:hidden; color:#FFFFFF; font-family:'Inter',sans-serif; }
  .zp-close .zp-art::after { background:linear-gradient(90deg, rgba(2,5,34,0.55) 0%, rgba(2,5,34,0.35) 55%, rgba(2,5,34,0.15) 100%); }
  .zp-close__in { position:relative; z-index:1; max-width:80rem; margin:0 auto; padding:clamp(56px,7vw,96px) clamp(1.25rem,4vw,2.5rem); display:grid; gap:clamp(40px,5vw,64px); }
  .zp-close h2 { font-family:'Geist',sans-serif; font-weight:600; font-size:clamp(20px,2.1vw,26px); line-height:1.2; margin:0 0 14px; }
  .zp-close p { font-size:15px; line-height:1.65; margin:0; max-width:520px; }
  .zp-close a:not(.zp-btn) { color:#FFFFFF; }
  .zp-close .zp-label { margin:26px 0 10px; }
  .zp-close .zp-text-link { text-decoration:underline; text-decoration-thickness:1px; text-decoration-color:rgba(255,255,255,0.5); text-underline-offset:3px; }
  .zp-close__row { display:flex; flex-wrap:wrap; gap:10px; }
  .zp-close__policy { max-width:640px; }
  .zp-close__dl { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:20px 40px; }

  @media print {
    .site-header, .mobile-nav-panel, .skip-link, footer, .zp-art, .zp-close, .zp-langs, .zp-dl,
    .zp-back { display:none !important; }
    .zp-hero { color:var(--db); }
    .zp-hero__in { padding:0 0 24px; }
    .zp-body p, .zp-body li { font-size:10.5pt; }
    .zp-sec { padding-top:18pt !important; padding-bottom:0 !important; }
    .zp-body a { text-decoration:none; }
  }
</style>"""


def art() -> str:
    layers = [3, 1, 2, 4, 5]
    spans = "".join(f'<span style="background-image:url(&quot;{IMG}/tbv-hero-{n}.webp&quot;)"></span>' for n in layers)
    return f'<div class="zp-art" aria-hidden="true">{spans}</div>'


CHROME_HEAD = (chrome_head.replace('<header class="site-header"', '<header lang="en" class="site-header"', 1)
               .replace('<div class="mobile-nav-panel"', '<div lang="en" class="mobile-nav-panel"', 1))
CHROME_FOOT = chrome_foot.replace('<footer ', '<footer lang="en" ', 1)


def head(title: str, desc: str, url: str, og_type: str, og_title: str, extra: str = "",
         lang: str = "en", skip: str = "Skip to content", og_image: str = "trust-but-verify-og.jpg") -> str:
    chrome = chrome_head if lang.startswith("en") else CHROME_HEAD
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(og_title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}{IMG}/{og_image}">
<link rel="canonical" href="{SITE}{url}">{extra}
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
<link rel="stylesheet" href="/assets/css/site.css?v={VERSION}">
</head>
<body>
<a class="skip-link" href="#main">{skip}</a>
<div>
<div class="zp" style="min-height:100vh;overflow-x:clip">

{chrome}<main id="main" tabindex="-1">
{STYLE}
"""


def tail(lang: str = "en") -> str:
    return f"""</main>

{chrome_foot if lang.startswith("en") else CHROME_FOOT}

</div>
</div>
<script src="/assets/js/site.js?v={VERSION}" defer></script>

</body>
</html>
"""


def lang_picker(current: str, ui: dict) -> str:
    items = []
    for lang in LANGS:
        if lang["code"] == current:
            items.append(f'<a class="zp-lang" href="{lang["page"]}" hreflang="{lang["code"]}" lang="{lang["code"]}" aria-current="page">{lang["name"]}</a>')
        else:
            items.append(f'<a class="zp-lang" href="{lang["page"]}" hreflang="{lang["code"]}" lang="{lang["code"]}" data-hv="hv1">{lang["name"]}</a>')
    return f'<div class="zp-langs" role="group" aria-label="{ui["langs"]}">{"".join(items)}</div>'


def pdf_buttons() -> str:
    out = []
    for lang in LANGS:
        out.append(f'<a class="zp-btn" href="{lang["pdf"]}" download hreflang="{lang["code"]}" lang="{lang["code"]}" data-hv="hv15">{lang["name"]} &#8595;</a>')
    return "".join(out)


def hero_publication(meta: dict[str, str], code: str, ui: dict) -> str:
    pdf = next(l["pdf"] for l in LANGS if l["code"] == code)
    return f"""<section class="zp-hero" data-screen-label="Publication Hero">
  {art()}
  <div class="zp-hero__in zp-col">
    <div class="zp-label">{meta['series']}</div>
    <h1>{meta['title']}</h1>
    <p class="zp-sub">{meta['subtitle']}</p>
    <div class="zp-hero__foot">
      <div class="zp-hero__meta zp-label"><span>{meta['event']}</span><span>{meta['date']}</span></div>
      <div class="zp-hero__actions">
        {lang_picker(code, ui)}
        <div class="zp-dl"><a class="zp-btn" href="{pdf}" download data-hv="hv15">{ui['download']} &#8595;</a></div>
      </div>
    </div>
  </div>
</section>
"""


def closing(publication: bool, code: str = "en") -> str:
    ui = UI[code]
    road = ui["road"] if publication else ""
    downloads = ""
    if publication:
        downloads = f"""
    <div class="zp-close__dl">
      <div class="zp-close__row"><span class="zp-label" style="margin:0 8px 0 0;align-self:center">{pdf_size(code, ui)}</span>{pdf_buttons()}</div>
      <a class="zp-text-link" href="/publications/" data-hv="hv1">&#8592; {ui['back_pubs']}</a>
    </div>"""
    return f"""
<section class="zp-close" data-screen-label="Closing">
  <div class="zp-art" aria-hidden="true"><span style="background-image:url(&quot;{IMG}/tbv-closing.webp&quot;)"></span></div>
  <div class="zp-close__in">
    <div class="zp-close__policy">
      <h2>{ui['policy_h']}</h2>
      <p>{nb_hyphens(ui['policy_1'] + road)}</p>
      <p style="margin-top:20px">{nb_hyphens(ui['policy_2'])}</p>
      <div class="zp-close__row" style="margin-top:18px"><a class="zp-btn" href="{POLICY_FORM}" data-hv="hv15">zurich@aisafety.ch</a></div>
    </div>{downloads}
  </div>
</section>
"""


# Marks the contents entry of the section being read. Without JS the list still works as links.
TOC_SCRIPT = """<script>
(function () {
  var links = Array.prototype.slice.call(document.querySelectorAll('.zp-toc a'));
  var targets = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  var ticking = false;
  function update() {
    ticking = false;
    var current = -1;
    targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top <= 140) current = i; });
    links.forEach(function (a, i) {
      if (i === current) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  update();
})();
</script>
"""


# ---------------------------------------------------------------- Pages

def plain(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).replace("‑", "-").strip()


def alternates() -> str:
    out = "".join(f'\n<link rel="alternate" hreflang="{l["code"]}" href="{SITE}{l["page"]}">' for l in LANGS)
    return out + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{PAGE}">'


en_h3_ids: list[str] | None = None
en_meta: dict[str, str] = {}
for lang in LANGS:
    code, ui = lang["code"], UI[lang["code"]]
    cite_seen.clear()
    first_cite.clear()
    meta, body = front_matter((kit_src / lang["md"]).read_text(encoding="utf-8"))
    sections = convert(body, en_h3_ids)
    if en_h3_ids is None:
        en_meta = meta
        en_h3_ids = [i for sec in sections for x in sec["html"] if isinstance(x, str)
                     for i in re.findall(r'<h3 id="([^"]+)"', x) if i != "annex-sources"]
    render_refs(sections, ui["back_cite"])

    intro = (f'<p class="zp-byline">{nb_hyphens(meta["byline"])}</p>\n'
             f'<p class="zp-blue zp-small" style="margin-bottom:2.6em">{nb_hyphens(meta["about"])}</p>\n')
    parts = []
    toc = []
    for sec in sections:
        lead = intro if sec["id"] == "key-points" else ""
        title = nb_hyphens(html.escape(sec["title"], quote=False))
        parts.append(f'<section class="zp-sec">\n{lead}<h2 id="{sec["id"]}">{title}</h2>\n{sec["html"]}\n</section>')
        sub = ""
        if sec["id"] in ("summary-of-the-roundtable", "annex"):
            subs = re.findall(r'<h3 id="([^"]+)">(.*?)</h3>', sec["html"])
            sub = "<ol>" + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in subs) + "</ol>"
        toc.append(f'<li><a href="#{sec["id"]}">{title}</a>{sub}</li>')

    # Meta description: the last key point, our recommendation for the Geneva summit.
    key_html = next(x for x in sections if x["id"] == "key-points")["html"]
    desc = plain(re.findall(r"<li>(.*?)</li>", key_html)[-1])
    og_title = f"{meta['title']}: {meta['subtitle'].split(':')[0].strip()}"
    og_image = "trust-but-verify-og.jpg" if code == "en" else f"trust-but-verify-og-{code}.jpg"

    reading = (head(f"{meta['title']} — Zurich AI Safety", desc, lang["page"], "article", og_title,
                    alternates(), lang=meta["lang"], skip=ui["skip"], og_image=og_image)
               + hero_publication(meta, code, ui)
               + '\n<div class="zp-body zp-read">\n<div>\n' + "\n\n".join(parts) + "\n</div>\n"
               + f'<nav class="zp-toc" aria-label="{ui["contents"]}"><div class="zp-label">{ui["contents"]}</div><ol>{"".join(toc)}</ol></nav>\n</div>\n'
               + TOC_SCRIPT
               + closing(True, code) + tail(meta["lang"]))
    out = repo / lang["page"].lstrip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(reading, encoding="utf-8")
    links = re.findall(r'href="(https?://[^"]+)"', "\n\n".join(parts))
    print(code, "sections:", [x["id"] for x in sections], "| citations:", sum(cite_seen.values()),
          "targets:", len(cite_seen), "| web links:", len(links), "| desc:", desc[:70])

meta = en_meta
EN = LANGS[0]

# Overview
overview_hero = f"""<section class="zp-hero zp-hero--short" data-screen-label="Publications Hero">
  {art()}
  <div class="zp-hero__in zp-col">
    <h1 style="margin-top:0;font-size:clamp(34px,4.6vw,60px);line-height:1.06">ZAIS publications</h1>
    <p class="zp-lede">Policy work by Zurich AI Safety: reports, briefs and roundtable summaries.</p>
  </div>
</section>
"""
overview_list = f"""
<section id="zais-pubs" class="zp-body" data-screen-label="ZAIS publications">
  <style>
    #zais-pubs .pub {{ display:grid; grid-template-columns:180px 1fr; gap:clamp(18px,3vw,32px); align-items:start; margin-bottom:clamp(40px,5vw,64px); }}
    #zais-pubs .pub__thumb img {{ display:block; width:180px; height:auto; }}
    #zais-pubs .zp-col > * {{ max-width:900px; }}
    #zais-pubs p {{ text-align:left; hyphens:manual; -webkit-hyphens:manual; }}
    #zais-pubs .pub__title {{ font-family:'Geist',sans-serif; font-weight:600; font-size:clamp(22px,2.2vw,26px); line-height:1.2; margin:0 0 6px; }}
    #zais-pubs .pub__title a {{ color:var(--db); text-decoration:none; }}
    #zais-pubs .pub__sub {{ font-size:17px; line-height:1.45; margin:0 0 12px; }}
    #zais-pubs .pub__meta {{ font-size:14px; line-height:1.5; margin:0 0 14px; }}
    #zais-pubs .pub__summary {{ font-size:16px; line-height:1.65; margin:0 0 16px; text-align:left; }}
    #zais-pubs .pub__links {{ display:flex; flex-wrap:wrap; gap:8px 28px; font-size:15px; }}
    @media (max-width:540px) {{ #zais-pubs .pub {{ grid-template-columns:96px 1fr; }} #zais-pubs .pub__thumb img {{ width:96px; }} }}
  </style>
  <div class="zp-col" style="padding-top:clamp(56px,7vw,96px);padding-bottom:clamp(64px,8vw,104px)">
    <article class="pub">
      <a class="pub__thumb" href="{PAGE}" tabindex="-1" aria-hidden="true"><img src="{IMG}/trust-but-verify.webp" width="432" height="611" alt="" loading="lazy" decoding="async"></a>
      <div>
        <h2 class="pub__title"><a href="{PAGE}">{meta['title']}</a></h2>
        <p class="pub__sub">{meta['subtitle']}</p>
        <p class="pub__meta">Roundtable summary · 16 December 2026 · Isaia Gisler, Vivian He, İrem Sena Kartal</p>
        <p class="pub__summary">{SUMMARY}</p>
        <div class="pub__links"><a href="{PAGE}" data-hv="hv13">Read online &#8594;</a><a href="{EN["pdf"]}" download data-hv="hv13">Download PDF ({EN["pages"]} pages, {EN["mb"]:.1f} MB)</a></div>
      </div>
    </article>
    <p style="font-size:16px;line-height:1.6;margin:0">Looking for research by our members? <a href="/research/" data-hv="hv13">See Member research &#8594;</a></p>
  </div>
</section>
"""
overview = (head("ZAIS publications — Zurich AI Safety",
                 "Policy work by Zurich AI Safety: reports, briefs and roundtable summaries.",
                 "/publications/", "website", "ZAIS publications — Zurich AI Safety")
            + overview_hero + overview_list + closing(False) + tail())
(repo / "publications/index.html").write_text(overview, encoding="utf-8")

