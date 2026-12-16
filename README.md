# zurich.aisafety.ch

The Zurich AI Safety website. Plain HTML, CSS and a little JavaScript: no build step, no
dependencies, no framework.

**Status: live.** GitHub Pages serves the `main` branch at <https://zurich.aisafety.ch> (see
`CNAME`). A push to `main` is live about a minute later, so check changes locally first.

The pages started as a conversion of a Claude Design canvas export. See
[docs/brand-system.md](docs/brand-system.md) for what the conversion changed and
[docs/baseline-behavior.md](docs/baseline-behavior.md) for the approved refinements since.

---

## Running it locally

You need a local web server. Asset paths are root-relative (`/assets/...`), so opening a file
directly with `file://` resolves them against your drive root and **nothing will load**: no
CSS, no images. This is the most common thing to get stuck on.

From the repo root:

```bash
python -m http.server 4321
```

Then open <http://localhost:4321>. Leave that terminal open, since closing it stops the server.

No Python? Either of these does the same job:

```bash
npx serve -l 4321
```

```bash
php -S localhost:4321
```

If you use Claude Code or a similar agent, `.claude/launch.json` is committed, so the agent can
start the server itself.

### After editing CSS, hard-refresh

Browsers cache `site.css` aggressively. **Ctrl+Shift+R** (Windows/Linux) or **Cmd+Shift+R**
(Mac). When you change `site.css`, `hover.css` or `site.js`, also bump the `?v=` query string
on every page (and on the `@import` of `hover.css` in `site.css`) so visitors get the new file.

---

## Pages

| Route | Page | Menu |
|---|---|---|
| `/` | Home | Home |
| `/programmes/open-meetups/` | Open Meetups | Activities ▾ |
| `/programmes/ai-futures/` | AI Futures | Activities ▾ |
| `/programmes/themed-events/` | AI Safety Weekly (renamed, URL kept) | Activities ▾ |
| `/programmes/ai-safety-fundamentals/` | AI Safety Fundamentals | Activities ▾ |
| `/about/` | About us, team and timeline | About us |
| `/publications/` | ZAIS publications (overview) | Publications ▾ |
| `/publications/trust-but-verify/` | Roundtable summary, English | via the overview |
| `/publications/trust-but-verify/de/`, `/fr/` | German and French versions | language switch |
| `/research/` | Member research | Publications ▾ |
| `/get-involved/` | Get involved | Button, top right |
| `/privacy/` | Privacy | Footer |
| `/professionals/`, `/professionals/guide/` | For professionals (hidden, see below) | none |

External menu links: Calendar goes to <https://luma.com/zais>, and Swiss AI Safety Days goes to
<https://swissaisafetydays.ch>.

Old Squarespace paths redirect with a meta refresh: `/agisf/` and `/ai-futures/` go to their
programme pages, and `/events/`, `/discussion-group/` and `/ml-bootcamp/` go to the homepage.

```
assets/css/site.css       Base styles, header, menus, breakpoints, hero gradient, reduced motion
assets/css/hover.css      Hover states (data-hv attributes), imported by site.css
assets/css/text-roll.css  Roll-on-hover link buttons
assets/js/site.js         Menus, sticky header, mobile menu, current-page marker, carousels,
                          timeline, scroll reveals, session tabs
assets/js/hero-binary.js  Animated weight-field hero background
assets/js/text-roll.js    Splits text for the roll-on-hover buttons
assets/img/               Photos and portraits
assets/img/gradient/      Pre-rendered hero gradient frames, see docs/brand-system.md
assets/img/papers/        Thumbnails for Member research, see docs/paper-thumbnails.md
assets/img/publications/  Hero art, cover thumbnail and link-preview images for publications
assets/pdf/               Publication PDFs (zais-<name>-<lang>.pdf)

docs/brand-system.md            The design system as built, and what the conversion changed
docs/baseline-behavior.md       Approved interaction and consistency refinements
docs/paper-thumbnails.md        How the Member research thumbnails are made
docs/original-site-inventory.md What the old Squarespace site contained (historical record)
sitemap.xml, robots.txt         Update the sitemap when you add or remove a page
```

---

## Publications

ZAIS's own policy work lives under `/publications/`. Member research (papers by members) is a
separate page at `/research/`.

Each publication is written once in Markdown and turned into two things:

- **The PDF**, built with the ZAIS PDF template (WeasyPrint). Its `DESIGN.md` is the spec,
  including how to translate a publication.
- **The reading page**, generated from the same Markdown by `build_pages.py`. The generator
  copies the header, mobile menu and footer from `research/index.html`, so regenerate the
  publication pages after a menu or footer change.

The template and the generator are not in this repo. Isaia has them. **Don't edit the
generated pages by hand.** Change the Markdown, rebuild the PDF and regenerate the pages, or
your edit is lost on the next run.

*Trust, but Verify* exists in English, German and French. The reading page in each language
links to the other two (`hreflang`), and each has its own PDF and link-preview image. The page
header and footer stay in English and are marked `lang="en"`.

---

## Contributing

**1. The markup keeps its inline styles.** That is deliberate: it is what kept the pages
identical to the design. Don't "tidy" the inline styles into classes without agreeing it first.

**2. Don't add a build step.** No npm, no bundler, no framework.

**3. Header and footer are duplicated across all 15 pages** (the redirect stubs have none).
Change the nav in one, change it in all of them, then regenerate the publication pages (see
above). Search to be sure:

```bash
rg -l 'aria-controls="publications-menu"' -g index.html
```

**4. Colour and type live in the markup, not in tokens.** Take values from the rendered pages.
Dark Blue is `#020522`, Zurich Blue `#2246BA`, headings are Geist and body text Inter.

**5. Nav dropdowns use CSS** (`:hover` / `:focus-within`) with semantic button triggers.
`site.js` adds the expanded state for screen readers, Escape to close, the current-page
underline and the fullscreen mobile menu. Keep the no-JS fallback.

**6. Hover rules need `!important`.** Inline styles beat class rules, so `hover.css` cannot
work without it. Add new hover states there, in the same form, and reference them with
`data-hv="…"`.

**7. Any animation goes inside a `prefers-reduced-motion` guard.**

### Checking your change

Serve the site, open the console on any page, and paste this. It checks every page for
horizontal overflow and for broken local links and images:

```js
(async () => {
  const pages = ['/','/about/','/get-involved/','/research/','/privacy/',
                 '/programmes/open-meetups/','/programmes/ai-futures/',
                 '/programmes/themed-events/','/programmes/ai-safety-fundamentals/',
                 '/publications/','/publications/trust-but-verify/',
                 '/publications/trust-but-verify/de/','/publications/trust-but-verify/fr/',
                 '/professionals/','/professionals/guide/'];
  const f = document.createElement('iframe');
  f.style.cssText='position:fixed;inset:0;height:900px;opacity:0;pointer-events:none;z-index:-9;border:0';
  document.body.appendChild(f);
  const urls = new Set();
  const local = u => { const x = new URL(u, location.href); if (x.origin === location.origin) urls.add(x.pathname); };
  for (const w of [1440, 768, 375]) {
    f.style.width = w + 'px';
    for (const p of pages) {
      await new Promise(r => { f.onload = r; f.src = p + '?v=' + Date.now(); });
      const d = f.contentDocument, win = f.contentWindow;
      await d.fonts.ready; await new Promise(r => setTimeout(r, 120));
      const sw = d.documentElement.scrollWidth, cw = d.documentElement.clientWidth;
      if (sw > cw + 1) console.warn(`OVERFLOW ${p} @${w}px  ${sw} > ${cw}`);
      if (w === 1440) {
        d.querySelectorAll('a[href]').forEach(a => local(a.getAttribute('href')));
        d.querySelectorAll('img[src]').forEach(i => local(i.getAttribute('src')));
        [...d.querySelectorAll('*')].forEach(e => {
          const m = win.getComputedStyle(e).backgroundImage.match(/url\("([^"]+)"\)/);
          if (m && !m[1].startsWith('data:')) local(m[1]);
        });
      }
    }
  }
  f.remove();
  const bad = (await Promise.all([...urls].map(async u =>
    ({u, s: (await fetch(u, {cache:'no-store'})).status})))).filter(r => r.s !== 200);
  console.log(bad.length ? bad : `all ${urls.size} links and assets OK`);
})();
```

Expected: no `OVERFLOW` warnings, and `all N links and assets OK`. External links (Luma, the
Member research thumbnails hosted on Squarespace, sources in publications) are not checked.

---

## Notes for coding agents

- Read [docs/brand-system.md](docs/brand-system.md) and
  [docs/baseline-behavior.md](docs/baseline-behavior.md) first.
- There is no test suite. The console snippet above is the regression check: run it and paste
  the result rather than asserting the change is fine.
- Pushing to `main` publishes. Work on a branch and merge only when the change is approved.
- The site works with JavaScript disabled apart from the carousels and the hero animation.
  Keep it that way.
- **`/professionals/` and `/professionals/guide/` are hidden on purpose.** Both carry
  `<meta name="robots" content="noindex">` and are not linked from the menu, because they roll
  out in batches through UTM-tagged links (`utm_campaign=professionals&utm_content=batch-1`) from
  November 2026. **At full rollout, remove the robots tag from both pages**, add them to the menu
  and the sitemap.

---

## Open items

1. **Placeholder photo notes.** Open Meetups and AI Safety Weekly each contain a "Photo
   placeholder TO CONFIRM" note with placeholder tiles. Both sit in sections that are hidden
   today, so visitors don't see them. Replace them with real photos before showing those
   sections.
2. **Duplicate portraits.** Four team portraits exist twice under different names
   (`Lukas_Fluri.jpg` and `team-lukas-fluri.jpg`, and so on), about 220 KB. Worth deduping when
   someone touches the Home or About page.
3. **Publication tools outside the repo.** The PDF template and `build_pages.py` live on
   Isaia's machine. Moving them into the repo would let others regenerate the publication pages.
