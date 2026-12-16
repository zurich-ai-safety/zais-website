"""ZAIS publication builder: Markdown in, print-ready A4 PDF out.

    python build.py src/trust-but-verify.md            -> out/trust-but-verify.pdf
    python build.py src/trust-but-verify.md --print    -> adds 3 mm bleed and crop marks
    python build.py src/trust-but-verify.md --dark     -> darker gradient variant (assets/dark/)
    python build.py src/trust-but-verify.md --html     -> also writes the HTML for checking

Needs: pip install weasyprint markdown
See README.md for the source conventions (front matter, boxes, authors' notes).
"""
import re, sys, html, pathlib
import markdown
from weasyprint import HTML, CSS

HERE = pathlib.Path(__file__).resolve().parent


def parse(src: str):
    meta, body = {}, src
    m = re.match(r"^---\n(.*?)\n---\n", src, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = src[m.end():]
    return meta, body


def render_body(md: str):
    out = markdown.markdown(md, extensions=["extra", "sane_lists"], output_format="html5")
    toc = []

    def h2(m):
        attrs, text = m.group(1) or "", m.group(2)
        num = re.match(r"(\d+)\.\s+(.*)", text, re.S)
        label_m = re.search(r'data-label="([^"]*)"', attrs)
        if num:
            n, text = int(num.group(1)), num.group(2)
            label = f"{n:02d}"
        else:
            n, label = None, (label_m.group(1) if label_m else "")
        attrs = re.sub(r'\s*data-label="[^"]*"', "", attrs)
        hid = f"s{len(toc) + 1}"
        toc.append((n, re.sub("<[^>]+>", "", text), hid))
        return f'<h2 id="{hid}" data-label="{html.escape(label)}"{attrs}>{text}</h2>'

    out = re.sub(r"<h2([^>]*)>(.*?)</h2>", h2, out, flags=re.S)
    # Annex citations: [a3] or [a1,3] -> superscripts linking to the annex sources (#a-ref-N).
    out = re.sub(r"\s?\[a([\d,]+)\]",
                 lambda m: '<sup class="ref">' + ", ".join(f'<a href="#a-ref-{n}">{n}</a>' for n in m.group(1).split(",")) + "</sup>", out)
    # Citation markers: [3] -> superscript; [n] -> red placeholder.
    out = re.sub(r"\s?((?:\[\d+\]\s?)*\[\d+\])",
                 lambda m: '<sup class="ref">' + ", ".join(f'<a href="#ref-{n}">{n}</a>' for n in re.findall(r"\d+", m.group(1))) + "</sup>", out)
    # Reference entries get anchors so the in-text numbers jump to them.
    out = re.sub(r'<p class="ref-item"><span class="rn">(\d+)</span>', r'<p class="ref-item" id="ref-\1"><span class="rn">\1</span>', out)
    out = re.sub(r"\s?\[n\]", r'<sup class="ref todo">[n]</sup>', out)
    # Justified text: WeasyPrint stretches the space after a plain hyphen in
    # compounds ("self - improvement"), so use non-breaking hyphens in words
    # (URLs left alone).
    def nbh(word):
        w = word.group(0)
        return w if "/" in w or "@" in w else re.sub(r"(?<=\w)-(?=\w)", "\u2011", w)
    out = "".join(seg if seg.startswith("<") else re.sub(r"\S+", nbh, seg)
                  for seg in re.split(r"(<[^>]+>)", out))
    # Wrap each h2 section so a section can sit on its own named page type.
    parts = re.split(r'(?=<h2 )', out)
    wrapped = [parts[0]]
    for part in parts[1:]:
        m = re.match(r'<h2[^>]*class="([^"]*)"', part)
        band = next((c for c in (m.group(1).split() if m else []) if c in ("band-right", "band-left")), "")
        wrapped.append(f'<section class="sec {band}">{part}</section>')
    return "".join(wrapped), toc


def page(meta, body, toc):
    g = lambda k, d="": meta.get(k, d)
    toc_html = "".join(
        f'<a href="#{i}"><span class="num">{"" if n is None else f"{n:02d}"}</span><span class="t">{t}</span></a>'
        for n, t, i in toc if t not in (g("toc_skip"),)
    )
    return f"""<!DOCTYPE html><html lang="{g('lang', 'en-GB')}"><head><meta charset="utf-8">
<title>{g('title')}</title><meta name="author" content="Zurich AI Safety">
<meta name="description" content="{html.escape(g('subtitle'))}"></head><body data-running="{html.escape(g('running', g('title')))}">
<section class="cover">
  <div class="wordmark">Zurich<br>AI Safety</div>
  <div class="series">{g('series')}</div>
  <div class="titleblock">
    {f'<div class="kicker">{g("kicker")}</div>' if g('kicker') else ''}
    <h1>{g('title')}</h1>
    <p class="subtitle">{g('subtitle')}</p>
  </div>
  <div class="foot"><span>{g('event')}</span><span>{g('date')}</span><span class="url">zurich.aisafety.ch</span></div>
</section>
<section class="front">
  <p class="byline">{g('byline')}</p>
  <div class="about"><p>{g('about')}</p>{f"<p>{g('citation')}</p>" if g('citation') else ""}</div>
  {f'<nav class="toc">{toc_html}</nav>' if g('toc') == 'yes' else ''}
</section>
<main>{body}</main>
<section class="back"><div class="inner">
  <div class="wordmark">Zurich<br>AI Safety</div>
  <h3>{g('label_about', 'About Zurich AI Safety')}</h3>
  <p>{g('about_zais')}</p>
  <div class="label">{g('label_contact', 'Contact')}</div>
  <p class="contact">zurich@aisafety.ch<br>zurich.aisafety.ch<br>PEAKS, Zeughausstrasse 31, 8004 Zurich</p>
</div>{f'<div class="foot">{g("backnote")}</div>' if g('backnote') else ''}</section>
</body></html>"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    src = pathlib.Path(args[0]).resolve()
    meta, md = parse(src.read_text(encoding="utf-8"))
    body, toc = render_body(md)
    doc = page(meta, body, toc)
    outdir = HERE / "out"; outdir.mkdir(exist_ok=True)
    stem = src.stem + ("-print" if "--print" in flags else "")
    if "--html" in flags:
        (outdir / f"{stem}.html").write_text(doc, encoding="utf-8")
    css = (HERE / "style.css").read_text(encoding="utf-8")
    if "--bands" in flags:
        css += "\n" + (HERE / "bands.css").read_text(encoding="utf-8")
        stem += "-bands"
    if "--dark" in flags:
        css = css.replace("assets/light/", "assets/dark/")
        stem += "-dark"
    extra = [CSS(string="@page { bleed: 3mm; marks: crop; }")] if "--print" in flags else []
    HTML(string=doc, base_url=str(HERE)).write_pdf(
        outdir / f"{stem}.pdf", stylesheets=[CSS(string=css, base_url=str(HERE) + "/")] + extra)
    from fix_links import fix
    fix(str(outdir / f"{stem}.pdf"))
    print("wrote", outdir / f"{stem}.pdf")


if __name__ == "__main__":
    main()
