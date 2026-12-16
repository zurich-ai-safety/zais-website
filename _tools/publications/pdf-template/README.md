# ZAIS publication template (A4 PDF)

Markdown in, print-ready PDF out. Built for "Trust, but Verify" (Dec 2026); reuse it for any ZAIS report, summary or brief.
Design rule (Isaia, 15 Dec 2026): as few colours and elements as possible. Two fonts (Geist SemiBold headlines, Inter for everything else with tabular figures), two text colours on white (Dark Blue text, Zurich Blue for small labels and markers), no boxes, no grey lines. Authors' "We note" additions (`*…*`) in Zurich Blue; italics only for the Chatham House note. Source titles are links. No tags above headings. The cover and back cover use a soft ZAIS website gradient (make_art.py). Every inside page has a gradient band on the left that changes pattern from page to page (5 patterns, cycling).
Layout idea borrowed from SAIF's verification report (Nov 2026): wide margins and one clear text column.

## Build
    pip install weasyprint markdown pillow numpy
    python build.py src/trust-but-verify.md            # out/trust-but-verify.pdf (screen / email)
    python build.py src/trust-but-verify.md --print    # adds 3 mm bleed + crop marks for a print shop
    python build.py src/trust-but-verify.md --html     # also writes the HTML, handy for debugging
    python build.py src/trust-but-verify.md --dark     # darker gradient variant (assets/dark/), file gets -dark
    python make_art.py                                 # regenerate assets/light and assets/dark (cover, back, page1-5 bands) from assets/setC-1..5.jpg

## Writing a new publication
Copy `src/trust-but-verify.md` and edit. Front matter (between the `---` lines) fills the cover, inside cover and back cover:
title, subtitle, kicker, series (shown before the kicker), event, date, running (footer text), byline (first line of page 2), about, citation, about_zais, backnote, toc (`yes` adds a contents list; off by default).

In the body:
- `## 1. Heading` becomes a numbered section with a small "01" label. `## Heading {: data-label="Overview" }` sets the label yourself.
- Add `.newpage` to start a section on a new page: `## Heading {: .newpage }`.
- `### Heading` subsection, `#### Label` small label.
- `> text` is an Authors' note (labelled automatically).
- `*text*` is italic (used for the authors' "We note" additions).
- References: `<p class="ref-item"><span class="rn">1</span>Source…</p>`.
- `[3]` becomes a superscript reference; `[n]` stays visible as a missing reference.
- `<div class="box" markdown>` / `<div class="highlight" markdown>` group a block (both render plain now; no boxes).
- `<p class="aim">` blue one-line lead; `<p class="meta"><b>Label</b> text</p>` small grey metadata line.
- Tables use normal Markdown pipes.

Page numbers (and the contents list, if `toc: yes`) are generated. The back cover follows the last page of text.

Fonts (OFL, Geist and Inter incl. Inter Italic) are in `fonts/`, so nothing needs installing.

## Sidebar on summary and context only
    python build.py src/trust-but-verify.md --bands    # plain inside pages; band only on sections marked .band-right / .band-left (file gets -bands)
Mark the headings: `## Key points … {: .band-right data-label="Summary" }`, `## Context {: .band-left data-label="Background" }`. Without `--bands` these classes are ignored and every page has the left sidebar. With `--bands` the page number sits in the footer on every page. v9 of Trust, but Verify uses `--bands`.

## Annex with its own sources
Cite annex sources as `[a3]` or `[a1,3]`; give each annex source `<p class="ref-item" id="a-ref-3">…`. The numbers link to those entries, separately from the main `[3]` references.
