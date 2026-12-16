# ZAIS publication design: final spec and build guide

This is the complete recipe for the final "Trust, but Verify" PDF, published 16 December 2026 (A4: 16 pages in English, 17 in German and French). It covers the design rules, the exact commands, and how to make versions in other languages. Everything needed is in this folder, so you don't have to reverse-engineer anything from the PDF.

## 1. Build the final PDF

```
pip install -r requirements.txt
python build.py src/trust-but-verify.md --bands            # out/trust-but-verify-bands.pdf (screen / email)
python build.py src/trust-but-verify.md --bands --print    # out/trust-but-verify-print-bands.pdf (3 mm bleed + crop marks)
```

`--bands` is required. It gives the final layout, with the gradient band only on page 2 and on Context. Without it, every page gets a left sidebar (the v8 layout). `--dark` swaps in the darker gradient set, which was not chosen.

Tested with Python 3.11+, WeasyPrint 70, Markdown 3.11, pypdf 6, Pillow, numpy and Pyphen 0.19.

## 2. Files

| File | Role |
|---|---|
| `src/trust-but-verify.md` | All content: front matter (cover, byline, back cover), body, References, Annex. The only file you edit for a new language. |
| `build.py` | Markdown to HTML to PDF. Handles section numbering, citations, links, non-breaking hyphens and the `--bands/--print/--dark` flags. |
| `style.css` | The whole design. |
| `bands.css` | Added on top of `style.css` by `--bands`. Plain pages, the band only on marked sections, page number in the footer. |
| `fix_links.py` | Runs automatically after every build. Gives each link a real click area (superscripts have zero line height) and turns citation jumps into explicit page jumps, so links work in every PDF viewer. |
| `make_art.py` | Regenerates `assets/light/` and `assets/dark/` (cover, back cover, bands) from the ZAIS website gradients `assets/setC-1..5.jpg`. Only needed if the art changes. |
| `fonts/` | Geist (Light 300, SemiBold 600) and Inter (Regular, SemiBold, Italic), all under the SIL Open Font License. Note: WeasyPrint in our setup does not load these files, so the PDFs use the system's Inter (install `fonts-inter`) and Geist is not used. Headings are therefore Inter, which was accepted on 15 Dec 2026. |

## 3. Design rules (agreed with Isaia and Zhasmin, 15 Dec 2026)

Principle: as few colours and elements as possible. Add something only if the text would be hard to read without it.

**Colours**
- Dark Blue `#020522` for all text on white.
- Zurich Blue `#2246BA` for:
  - citation numbers
  - list dashes
  - reference numbers
  - links
  - the authors' "We note" additions
  - the Chatham House note
  - the footer
- White for text on the gradient.
- No other colours, no grey, no red, no beige.

**Fonts**
- Geist SemiBold 600 for headings and the cover title. Geist Light 300 for the cover subtitle.
- Inter for everything else: Regular 400 body text at 9.4 pt with 1.55 line height and tabular figures; SemiBold 600 for the byline and labels.
- No italics on any visible text. One convention marks non-roundtable text: upright Zurich Blue. That applies to the "We note" sentences and the Chatham House note.

**Elements**
- No boxes, no rules, no grey lines, and no tags above headings.
- Bullets are a 2 mm Zurich Blue dash.

**Body text**
- Justified, with automatic hyphenation in the document language.
- Compound words such as "co-founder" use non-breaking hyphens (`build.py` does this automatically), because justification otherwise opens gaps around the hyphen.
- References and Sources are left-aligned.

**Page**
- A4. Text column 136 mm on every page.
- Plain pages: margins 26 mm top and bottom, 37 mm left and right. Footer has the running title on the left and the page number on the right, in Inter 600, 6.8 pt, uppercase, Zurich Blue.

**Bands (`bands.css`)**
- Page 2 (byline, note, Key points): 34 mm gradient band on the right. Text margins 22 mm left, 52 mm right.
- Context: band on the left. Text margins 52 mm left, 22 mm right.
- The band carries the wordmark "Zurich / AI Safety" in white at the top. The page number stays in the footer.
- The section after Context starts on a new page.

**Headings**
- h2 in Geist 600, 16.5 pt. h3 in Geist 600, 11.5 pt.
- "Summary of the Roundtable" must fit on one line.

**Cover**
- Light website gradient (`assets/light/cover.jpg`), with no weight-field numbers.
- Wordmark at top left. Series "ROAD TO GENEVA" at top right.
- Title "Trust, but Verify" in Geist 600, 58 pt. Subtitle is the long question, in Geist 300, 17 pt.
- Footer has three parts: "Roundtable · ETH Zurich · 6 November 2026", "Summary · 16 December 2026", and zurich.aisafety.ch.

**Page 2**
- Small byline "Summary by …" in Inter 600.
- Chatham House note in Zurich Blue at 8.6 pt.
- Then straight into "Key points and authors' recommendations". There is no table of contents (`toc: yes` would add one).

**Order of sections**
1. Cover
2. Key points
3. Context (band)
4. Summary of the Roundtable
5. Authors' conclusions and recommendations
6. References (new page)
7. Annex: Background Note (new page), with its Sources on a new page
8. Back cover

**Back cover**
- Mirrored gradient, About Zurich AI Safety, and Contact.
- No © line.

**Links**
- Main citations `[3]` and `[1] [2]` become Zurich Blue superscripts that jump to References (`#ref-N`).
- Annex citations `[a3]` and `[a1,3]` jump to the annex Sources (`#a-ref-N`).
- Source titles link to their web pages.

## 4. Writing conventions in the Markdown

- **Front matter keys:**
  - `lang`
  - `title`, `subtitle`, `series`
  - `event`, `date` (the two left parts of the cover footer)
  - `running` (footer text)
  - `byline`, `about` (the note on page 2)
  - `about_zais`
  - `label_about`, `label_contact` (back-cover headings)
  - `backnote` (optional)
  - `toc` (optional)
- **Section that gets a band:** `## Heading {: .band-right }` or `{: .band-left }`.
- **Section that starts a new page:** `{: .newpage }`.
- **"We note" additions:** `*We note that …*`. These render upright in Zurich Blue, not italic.
- **Main reference entries:** `<p class="ref-item"><span class="rn">N</span>Publisher, <a href="URL">Title</a>, date.</p>`, inside `<div class="refs" markdown>`. Ids are added automatically.
- **Annex source entries:** `<p class="ref-item" id="a-ref-N"><span class="rn">N</span>…</p>`. Write the id yourself.
- **Annex sub-heading for Sources:** `### Sources {: .annex-sources }`. This forces a new page.

## 5. Making a version in another language

1. Copy `src/trust-but-verify.md` to, for example, `src/trust-but-verify-de.md`.
2. Translate the text and change the front matter:
   - `lang: de-CH`, `fr` or `it`. This drives hyphenation, so it must be right. Pyphen has de_CH, de_DE, fr, it and en_GB.
   - `title`, `subtitle`, `series`, `event`, `date`, `running`, `byline`, `about`, `about_zais`.
   - `label_about` (for example "Über Zurich AI Safety") and `label_contact` (for example "Kontakt").
3. **Keep all markup exactly as it is.** Translate only the visible text. That means keeping:
   - `{: .band-right }` on Key points and `{: .band-left }` on Context.
   - `{: .newpage }` on References and the Annex, and `{: .annex-sources }`.
   - Every citation marker `[n]` and `[aN]`, attached directly after the word or punctuation it belongs to.
   - Every `<p class="ref-item" …>` line, with its `href` and `id`.
   - `data-running="…"` on Key points and on the Annex heading. These set the page footer, so translate the text inside the quotes (for example "Trust, but Verify · Anhang: Hintergrundpapier").
   - `*…*` around the "We note" sentences.
   - Source titles normally stay in their original language. Only connecting words such as "accessed" need translating.
4. Build: `python build.py src/trust-but-verify-de.md --bands` (and `--print`).
5. Check:
   - Headings fit, especially the one-line rule for "Summary of the Roundtable". German runs about 20–30% longer, so shorten the wording or accept two lines.
   - Key points still fit on page 2. For languages other than English, `bands.css` already sets the Key points bullets at 9 pt with tighter spacing (added 16 Dec 2026 for German and French).
   - Run the link check below.

Link check (the counts should match the English version: 86 internal links, 112 web links, and 22 + 48 reference targets):

```
python -c "import pypdf,sys;r=pypdf.PdfReader(sys.argv[1]);a=[x.get_object() for p in r.pages for x in (p.get('/Annots') or [])];print('web',sum('/URI' in x.get('/A',{}) for x in a),'internal',sum('/Dest' in x for x in a))" out/trust-but-verify-de-bands.pdf
```

**Fonts for other scripts.** Geist and Inter cover all Latin-script languages, including German, French, Italian and Romansh, as well as Greek and Cyrillic. They do not cover Chinese, Japanese, Korean or Arabic. For those:
- Add an OFL font such as Noto Sans SC or Noto Sans Arabic to `fonts/`.
- Declare it with `@font-face` in `style.css`.
- Add it as a fallback after Inter, for example `font-family: "Inter", "Noto Sans SC"`, in the `html` rule and in each `"Geist", "Inter"` declaration.
- For Arabic, also set `dir: rtl` on `html`. The band side may also need swapping, which is untested.

## 6. Prompt for Claude (to reuse)

> Use the ZAIS PDF template in this folder. Read DESIGN.md first and follow it exactly; do not change style.css or bands.css. Create src/<name>-<lang>.md by translating src/trust-but-verify.md into <language>, keeping every attribute, citation marker, link, id and `*…*` span unchanged, and setting lang, the front-matter text and label_about/label_contact. Build with `python build.py src/<file>.md --bands` and `--bands --print`, then run the link check in DESIGN.md section 5 and report the page count and link counts.
