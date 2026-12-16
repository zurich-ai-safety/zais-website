# Publication tools

Everything needed to update a ZAIS publication: the PDF template and the scripts that turn the
same Markdown into the reading pages on the website.

This folder starts with `_` on purpose. GitHub Pages runs the site through Jekyll, which skips
folders starting with `_`, so none of this is served on zurich.aisafety.ch.

```
pdf-template/          The PDF template (WeasyPrint). DESIGN.md is the spec, read it first.
pdf-template/src/      The Markdown sources: trust-but-verify.md (English), -de.md, -fr.md
build_pages.py         Markdown and PDFs → /publications/ pages (no packages needed)
make_covers.py         Cover thumbnail and link-preview images from the PDFs
make_web_art.py        Hero and closing-band art for the pages (only if the art changes)
```

## One-time setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r _tools/publications/pdf-template/requirements.txt
```

You also need:

- **poppler-utils** for `pdfinfo` and `pdftoppm` (Debian/Ubuntu: `sudo apt install poppler-utils`).
- **Inter installed as a system font** (Debian/Ubuntu: `sudo apt install fonts-inter`). The
  PDFs use the system's Inter. WeasyPrint in this setup does not load the font files in
  `pdf-template/fonts/`, so Geist is not used and headings are set in Inter, as agreed. Without
  Inter installed, the PDFs fall back to another font and the page breaks change.

## Changing the text of Trust, but Verify

Run these from the repo root.

1. **Edit the Markdown** in `pdf-template/src/`. A change to the content usually needs to go
   into all three languages. Keep the markup as it is (DESIGN.md section 5 lists what to keep).

2. **Build the PDFs:**

   ```bash
   cd _tools/publications/pdf-template
   for f in trust-but-verify trust-but-verify-de trust-but-verify-fr; do
     ../../../.venv/bin/python build.py src/$f.md --bands
   done
   cd ../../..
   ```

   Add `--print` for a print-shop version with bleed and crop marks. That one is not used on
   the website.

3. **Check the PDFs** in `pdf-template/out/`:
   - English 16 pages, German and French 17.
   - The key points fit on page 2. German and French use slightly tighter bullets for this
     (`bands.css`).
   - The link check in DESIGN.md section 5 gives 112 web links and 86 internal links.

4. **Copy them to the website:**

   ```bash
   O=_tools/publications/pdf-template/out
   cp $O/trust-but-verify-bands.pdf    assets/pdf/zais-trust-but-verify-en.pdf
   cp $O/trust-but-verify-de-bands.pdf assets/pdf/zais-trust-but-verify-de.pdf
   cp $O/trust-but-verify-fr-bands.pdf assets/pdf/zais-trust-but-verify-fr.pdf
   ```

5. **Regenerate the pages,** and the preview images if the cover changed:

   ```bash
   python3 _tools/publications/build_pages.py
   .venv/bin/python _tools/publications/make_covers.py
   ```

   `build_pages.py` reads the page counts and file sizes from the PDFs, so build the PDFs first.

6. **Check locally** with the console snippet in the main README, then commit on a branch.

Never edit the generated pages in `/publications/` by hand. The next run overwrites them.

## After a menu or footer change

`build_pages.py` copies the header, mobile menu and footer from `research/index.html`. After
changing them there (and on every other page), run `python3 _tools/publications/build_pages.py`
so the publication pages match.

## Where the website text lives

- **Publication text:** the Markdown files.
- **Interface text** of the reading pages, in all three languages: the `UI` table near the top
  of `build_pages.py`. That covers "Contents", "Download PDF", the "Our policy work" band and
  the back link.
- **Overview line** on `/publications/`: `SUMMARY` in `build_pages.py`.

## Adding a second publication

`build_pages.py` is written for Trust, but Verify: the page address, the languages, the section
anchors and the overview entry are set in the script. A second publication needs a new Markdown
file in `pdf-template/src/` and a change to the script, so the overview lists both and builds a
reading page for each. The PDF template itself works for any publication (see
`pdf-template/README.md`).
