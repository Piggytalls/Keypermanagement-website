# Workflow: Build / Update the Keyper Landing Page

## Objective
Produce and maintain `index.html` (plus `robots.txt` and `sitemap.xml`) for
the Keyper property management landing page — a single static, SEO-optimized
page — without ever hand-editing generated HTML directly.

## Required inputs
- `content/landing_pages.yaml` — the SEO landing pages (one entry per page,
  rendered through `templates/landing.html.j2` to `<slug>.html`). Read the
  rules block at the top of that file before adding or editing a page —
  they exist to stop the two things that actively harm rankings
  (cannibalising the homepage, and near-duplicate copy across pages).
- `content/site_content.yaml` — every piece of editable text on the site:
  business info & contact details, SEO metadata, hero copy, services, "why
  us" points, process steps, plans, service areas, FAQ, contact section,
  footer, legal (last-updated date for Privacy/Terms). This is the only file
  a content change should touch.
- `brand_assents/keyper_logo_centered.png` — the source brand logo (flat
  background, not transparent). Only touch this if the logo itself changes.
- `tools/icons.py` — the icon library. Every icon used anywhere on the site
  is defined here once, referenced by name from the YAML (e.g. `icon: key`).
  Only touch this to add a new icon or fix an existing glyph.
- `templates/index.html.j2`, `templates/privacy.html.j2`,
  `templates/terms.html.j2`, `templates/robots.txt.j2`,
  `templates/sitemap.xml.j2` — one Jinja source per generated page/file.
  Only touch these to change a page's structure (new section, reordered
  blocks, new schema field) — not for text changes, which belong in the YAML.
- `templates/_header.html.j2`, `templates/_footer.html.j2`,
  `templates/_head-assets.html.j2` — shared partials included by every page
  template (top bar with email + social icons, nav/footer markup, favicons,
  font preload, stylesheet link). Edit these once to change something that
  appears on every page. They rely on a `subpage` context variable (see
  "Adding a new page" below) to know whether in-page anchors like
  `#services` need an `index.html` prefix. `footer.social` in the YAML
  drives both the top bar's icons and the footer's — one list, two
  placements — so adding/removing a social link only needs one edit.
- `assets/css/styles.css`, `assets/js/main.js` — static design system and
  interaction logic (brand colors/typography, mobile nav, FAQ accordion,
  scroll reveal, post-submit confirmation banner). Hand-edited directly; not
  templated, since design tokens change far less often than content and
  don't need YAML indirection.
- `assets/fonts/*.woff2` — self-hosted Inter/Poppins (Latin subset only,
  weights 400/500/600/700). Loaded via `@font-face` in `styles.css`, not
  Google's font CDN — see "Known issues" below for why.
- `assets/img/photos/*.jpg` — AI-generated (Higgsfield `soul_location`)
  photography woven into the page as "spotlight" panels (see `spotlights` in
  the YAML and `templates/_spotlight.html.j2`), not a real photo gallery.
  These are illustrative, not photos of actual managed properties — see
  "Known issues" below for the generation process and "Outstanding items"
  for when to replace them with real photography.

## Tools (in order of use)

### 1. `tools/prepare_brand_assets.py`
Derives every logo/favicon asset from the one source file in
`brand_assents/`. Only needs re-running when the source logo changes.

```
python3 tools/prepare_brand_assets.py
```

Produces in `assets/img/`:
- `keyper-logo.png` — verbatim copy of the source
- `keyper-logo-transparent.png` — background color-keyed out, used in the
  header (on light bg) and footer (inverted to white via CSS `filter` —
  this only works because the background is actually transparent, not just
  the same color as the page)
- `favicon-512.png`, `favicon-32.png`, `favicon-16.png`,
  `apple-touch-icon.png` — square crops of just the house+key mark

**Known constraint:** the icon-mark crop uses a hardcoded search window
(`ICON_SEARCH_Y`, `ICON_SEARCH_X_MAX` in the script) tuned to the current
logo's layout. If a redesigned logo has the glyph in a different position,
re-tune those two constants (or crop manually) before re-running.

### 2. `tools/build_site.py`
Renders `content/site_content.yaml` through the Jinja2 templates in
`templates/` into `index.html`, `privacy.html`, `terms.html`, `robots.txt`,
and `sitemap.xml` at the project root. Also injects `current_year` and
`build_date` (today's date, used for sitemap `<lastmod>`) as template
globals.

```
python3 tools/build_site.py
```

This is the **only** thing that should ever write those five files. They
each carry a "GENERATED FILE — do not hand-edit" header; if you find
yourself about to edit `index.html` directly, stop — the change belongs in
`content/site_content.yaml` (text/data) or the relevant `templates/*.j2`
file (structure), then rerun this script.

**Adding a new SEO landing page** (the usual case — an area or a service):
1. Add an entry to `content/landing_pages.yaml`, following the rules block
   at the top of that file. Give it 3 `related` slugs.
2. Link it from `footer.columns` and/or `services.explore` in
   `content/site_content.yaml` so it isn't orphaned.
3. Run `python3 tools/build_site.py`. The page, its sitemap entry and its
   Service/Breadcrumb/FAQ schema are all generated automatically — no
   template or build-script change needed.
4. Run the SEO checks in the verification section and view the page.

**Adding a new top-level page** (e.g. a future blog or About page):
1. Add a `templates/<name>.html.j2` that includes `_head-assets.html.j2` in
   its `<head>`, sets `{% set subpage = true %}` before including
   `_header.html.j2`, then includes `_footer.html.j2` before `</body>`.
   `subpage = true` makes the header/footer partials prefix in-page anchors
   (e.g. `#services`) with `index.html` so nav links still work from a
   subpage — omit it only for `index.html.j2` itself.
2. Add it to the `targets` dict in `tools/build_site.py`.
3. Add a `<url>` entry for it in `templates/sitemap.xml.j2`.
4. Link to it from wherever makes sense (e.g. `footer.columns` in the YAML).

### Dependencies
```
pip install -r requirements.txt   # Jinja2, PyYAML, Pillow
```

## Site structure (multi-page, Nov 2026)
The site is no longer a single page. Top-level pages each have their own
template and content block under `site_pages` in `content/site_content.yaml`:
`services.html`, `plans.html`, `areas.html`, `about.html`, `contact.html`
(templates `<name>.html.j2`, registered in the `targets` dict in
`tools/build_site.py` and listed in `templates/sitemap.xml.j2`). Shared
pieces live in partials: `_page_meta.html.j2` (meta tags + breadcrumb
schema), `_page_hero.html.j2` (photo hero on inner pages),
`_contact_form.html.j2` (form + contact details, used on the homepage and
contact page), `_cta_band.html.j2`. Import macros `with context` or they
cannot see the YAML data. Navigation items carry a `key`; each template sets
`active` to highlight the current page. The menu collapses to the toggle
below 1080px because six items no longer fit beside the phone and CTA.
`hero-villa.jpg` and `about-keys.jpg` are Unsplash stock photos (Unsplash
License) — replace them with real Keyper photography when available.

## Standard operating procedure

**To change site text, contact info, services, plans, FAQ, or SEO copy:**
1. Edit `content/site_content.yaml`.
2. Run `python3 tools/build_site.py`.
3. Verify (see below).

**To change page structure or add a new section:**
1. Edit `templates/index.html.j2` (and add any new content fields to
   `content/site_content.yaml`).
2. If new icons are needed, add them to `tools/icons.py` first, then
   reference by name from the YAML/template.
3. Run `python3 tools/build_site.py`.
4. Verify.

**To change the logo:**
1. Replace `brand_assents/keyper_logo_centered.png`.
2. Run `python3 tools/prepare_brand_assets.py`.
3. Check `assets/img/keyper-logo-transparent.png` visually — if the crop
   is off, adjust `ICON_SEARCH_Y`/`ICON_SEARCH_X_MAX` in
   `tools/prepare_brand_assets.py` and rerun.
4. Run `python3 tools/build_site.py` (in case any logo-derived text/paths
   changed) and verify.

**To change brand colors/fonts:**
Edit the CSS custom properties at the top of `assets/css/styles.css`
directly (`:root { --bark: ...; }` etc.) — no rebuild needed, it's static.

## Verification

### 1. `tools/check_seo.py` — run this after every build
```
python3 tools/build_site.py && python3 tools/check_seo.py
```
Exits non-zero on failure, so it can gate a commit. It catches the things
that are invisible in a browser but cost rankings:
- duplicate title / description / H1 / slug / FAQ question across pages
- near-duplicate body copy between landing pages (Jaccard > 0.45)
- thin pages (< 400 words)
- meta titles > 70 chars and descriptions > 165 chars (SERP truncation),
  including the homepage's
- homepage H1 losing the target phrase
- malformed JSON-LD, missing canonicals, multiple or zero `<h1>`
- broken internal links and assets
- pages missing from `sitemap.xml`, and orphaned pages linked from nowhere

### 2. Visual check
No test suite exists for a static marketing page — verify visually:
```
python3 -m http.server 8791 &
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --screenshot=.tmp/preview.png \
  --window-size=1440,4600 http://localhost:8791/index.html
```
Then read `.tmp/preview.png` (or view http://localhost:8791/ in a normal
browser) and check the changed section renders as expected before
considering the change done. Also spot-check `privacy.html`/`terms.html` if
a shared partial (`_header`, `_footer`, `_head-assets`) or `styles.css`
changed, since they render on every page. Kill the server afterward
(`pkill -f "http.server 8791"`).

**Don't trust `--screenshot ... --window-size=W,H` for narrow/mobile
widths on this machine's Chrome (149.x).** It renders at some other
internal width (observed: floors around 390-500px) and then scales the
output PNG down to the requested `W,H` — so a `--window-size=390,140`
screenshot can show elements as "cut off past the right edge" that are
actually fine at a real 390px viewport. This looks exactly like a
horizontal-overflow bug but isn't one. To check real narrow-viewport
layout, drive Chrome via CDP instead: launch with
`--remote-debugging-port=<port>`, open its websocket from
`GET localhost:<port>/json/list`, send
`Emulation.setDeviceMetricsOverride` with explicit `width`, `height`,
`deviceScaleFactor` (2, not 1 — needed to get a true sub-450px result
in practice) and `mobile: true`, *then* `Page.captureScreenshot` or
`Runtime.evaluate` for `getBoundingClientRect()`/`innerWidth`. Node 20+'s
built-in global `WebSocket` can drive this with no extra packages.

## SEO notes
The realistic ceiling for on-page work is worth stating plainly, because it
sets expectations for everything below: on-page SEO makes the site
*eligible* to rank. It does not beat an established competitor on its own.
For "property management Paphos" the incumbents include a 15-year-old
business and an exact-match domain (`paphospropertymanagement.com`), and
the brand name collides with an unrelated PropTech company (`realkeyper.com`)
plus `keypmg.com`. What actually moves local rankings from here is the
Google Business Profile (which already exists — the `google_maps_url`
resolves to a real listing, and `business.latitude`/`longitude` are read
off it), genuine reviews, and local citations/backlinks. None of those live
in this repo.

What the repo does control, and the rules that keep it working:

- **The homepage H1 carries the target phrase, not the tagline.** It reads
  "Property Management in Paphos, Cyprus", with "The Keeper of Your Paphos
  Home" demoted to the eyebrow above it. This was a deliberate trade of
  brand voice for ranking signal — don't swap them back without knowing
  that's the trade.
- **Nothing may target "property management Paphos" except the homepage.**
  Two pages aimed at one phrase split the signal between two weaker pages
  instead of concentrating it (keyword cannibalisation). This is why there
  is no `/property-management-paphos` page: `index.html` *is* that page.
  Area pages target `<service> <village>`; service pages target the job.
- **Every landing page needs genuinely different copy.** Near-duplicate
  pages read as thin content and can drag the whole domain down. Current
  state: highest pairwise body-copy similarity is 0.26 (Jaccard over word
  sets), all pages 420–590 words, no repeated title, description, H1 or FAQ
  question anywhere. Re-check after adding a page — there's a script in the
  verification section below.
- **No page may be orphaned.** Landing pages are linked from
  `footer.columns` (Services / Areas We Cover) and from `services.explore`
  on the homepage, which renders the pill links under the services CTA.
  Body links carry more weight than footer links, which is why the money
  pages appear in both. Adding a page means adding it to at least one.
- **Footer columns are capped at three.** `.footer-top` is a five-column
  grid (`1.4fr 1fr 1fr 1fr 1.1fr`) = brand + 3 YAML columns + Contact. A
  fourth column needs the CSS changed too.
- **The Areas section still has no visible per-district list.** Area links
  live in the footer and the services pill row instead — deliberately, so
  the earlier decision about that section (see below) stays intact.

## Known issues / lessons learned
- **Services are grouped, not one flat grid.** `services.groups` is a list of
  `{label, note, featured?, items[]}` — rendered by `index.html.j2` as a
  labelled band per group (uppercase label + note on one rule, then the
  3-up card grid). Fifteen undifferentiated cards in a single grid gave the
  section no hierarchy and buried the repair/renovation work in the middle
  of it. Two constraints when editing:
  1. **Keep each group's `items` a multiple of 3** — the grid is 3-up at
     desktop, so any other count leaves an orphan card alone on the last
     row. This is why "Owner Reporting" sits under *Looking After It* and
     "Maintenance Team On Call" under *Always On Hand* rather than in the
     more obvious group for each.
  2. **`featured: true` on exactly one group.** It applies the dark
     `--slate` card treatment borrowed from `.plan-card.featured`. It's
     currently on *Fixing & Improving It* because repairs/renovations/damp
     is what the business wants to push. Two dark groups would cancel the
     emphasis out.
- **Below-the-fold CDP screenshots come out blank — use a tall viewport.**
  `main.js` reveals `[data-reveal]` elements via IntersectionObserver, so
  anything outside the viewport on load stays at opacity 0. With
  `Page.captureScreenshot` + `captureBeyondViewport: true` that silently
  produces a correctly-sized but *empty* PNG for everything past the first
  screen — it looks like a rendering failure but the page is fine. Pass a
  tall `height` (6000 worked) to `Emulation.setDeviceMetricsOverride`; only
  `width` matters for layout. The plain `--screenshot --window-size=W,H`
  path doesn't hit this because H is the whole viewport.
- **The Areas section deliberately doesn't name sub-districts anymore.**
  An earlier version broke coverage down into a chip list + a hand-drawn
  hub-and-spoke map naming all 8 `areas_list` entries — the business
  preferred a single unified "we cover all of Paphos" message with no
  district-by-district breakdown, so `areas_section` now just renders an
  eyebrow/heading/intro plus one photo (`areas_section.image`,
  `assets/img/photos/paphos-harbour.jpg`, AI-generated like the spotlight
  photos). `areas_list` still exists in the YAML and still drives the
  areas marquee, the contact form's location `<select>`, and the JSON-LD
  `areaServed` schema (invisible to visitors, still valuable for local
  SEO) — only the *visible, named* breakdown was removed. Don't re-add a
  visible per-area list without checking this is still wanted.
- **`aspect-ratio` + `<img width height>` attributes fight each other —
  set `height: auto` explicitly.** Every photo `<img>` on this site sets
  `width`/`height` attributes (for CLS prevention before the image loads)
  *and* a CSS `aspect-ratio` (so the box resizes responsively). Without an
  explicit `height: auto` in CSS, the browser used the raw `height`
  attribute pixel value as a fixed height regardless of the image's
  actual rendered width, silently ignoring `aspect-ratio` and producing a
  stretched/cropped result — e.g. the Areas photo (35:16 crop) rendered as
  a near-square box until this was fixed. It went unnoticed on the
  spotlight photos (3:2 CSS ratio) purely because their attribute
  height/width already happened to be a 3:2 pair, masking the same bug.
  Always pair `width: 100%; aspect-ratio: X/Y;` with `height: auto;` on
  any `<img>` that also carries HTML `width`/`height` attributes.
- **Don't invent specific property/client details.** The hero card
  originally said "Latest inspection — Villa Elia, Peyia · report sent
  today" — a fabricated specific example that reads as a real client
  property. Replaced with an honest, non-specific stat ("Covering Paphos
  district-wide — 8 areas, one dedicated team"). Same principle as not
  fabricating testimonials: don't invent specific, checkable claims about
  real people or properties.
- **Flat-background logo + CSS invert filter = blank box.** The source
  brand logo has an opaque background rectangle, not transparency. Applying
  `filter: brightness(0) invert(1)` (to show it in white on the dark
  footer) to the *opaque* version turns the entire rectangle solid white,
  not just the mark. Fix: always use
  `assets/img/keyper-logo-transparent.png` (produced by
  `prepare_brand_assets.py`) anywhere the logo needs to sit on a non-Paper
  background or be color-inverted.
- **Favicons need the icon mark alone, not the full wordmark.** A favicon
  built from the full "house+key + Keyper + tagline" lockup scaled down to
  16–32px is illegible. `prepare_brand_assets.py` crops just the house+key
  glyph before generating favicon sizes.
- **Google Fonts CDN is a GDPR risk for an EU-based site.** Loading fonts
  from `fonts.googleapis.com`/`fonts.gstatic.com` sends every visitor's IP
  to Google before consent — this was the subject of real EU court rulings.
  Fonts are self-hosted instead: `assets/fonts/*.woff2` were pulled once
  with `curl -A "<modern browser UA>" "https://fonts.googleapis.com/css2?..."`
  to get the actual `fonts.gstatic.com` file URLs, downloaded, and wired
  into `@font-face` rules at the top of `styles.css` (Latin subset only —
  this site has no non-Latin content). If a new weight/family is ever
  needed, repeat that process rather than re-adding the CDN `<link>`.
- **Contact form → FormSubmit, not Formspree.** Formspree now requires a
  signup to get a form ID; the genuinely no-signup option is FormSubmit
  (`https://formsubmit.co/<email>`, form `action` in `index.html.j2`). It
  redirects to `_next` (set to `{{ business.domain }}/?sent=true#contact`)
  on success; `main.js` detects `?sent=true` on load, swaps the form note
  for a success message, and cleans the URL via `history.replaceState`.
  First-ever submission triggers a one-time confirmation email to
  `business.email` that must be clicked to activate delivery.

- **AI-generated photography needs a "no people" prompt and still needs a
  visual check.** `assets/img/photos/*.jpg` were generated with
  `higgsfield generate create soul_location --prompt "..." --aspect_ratio 3:2
  --wait`, then resized to 1400px-wide JPEG (quality 82) with Pillow — the
  raw 2016px PNGs are ~3-5MB, far too heavy for a page image. First attempts
  at the villa-exterior and bedroom shots came back with unwanted people and
  a rendering artifact (a blank rectangle) respectively; re-prompting with
  explicit "no people, no figures, no humans", "no blank patches", and a
  changed camera angle fixed both. Always view generated images at full
  size before shipping them — don't assume the first result is clean.

## Outstanding items owned by the business, not this pipeline
- The `spotlights` photos in `content/site_content.yaml` are AI-generated
  illustrative imagery (see above), not real photos of properties Keyper
  manages. Swap in real photography as soon as it exists — genuine photos of
  actual managed villas/pools would be a meaningful trust upgrade over
  synthetic images, the same way real testimonials would beat having none.
- No live social pages exist yet — `footer.social` only lists WhatsApp
  (a real, working link). Add Facebook/Instagram entries once those pages
  exist; don't link to placeholder `#` hrefs, they read as broken/unfinished.
- No real testimonials/reviews exist yet, so none are featured. Once you
  have genuine ones (with attribution), a testimonials section with
  `Review`/`AggregateRating` schema would be a meaningful SEO/trust addition
  — don't fabricate reviews in the meantime.
- `privacy.html` / `terms.html` are standard boilerplate covering the
  contact form's data flow (FormSubmit as processor, GDPR rights, Cyprus
  jurisdiction). Have a lawyer review before relying on them.
- No analytics/Search Console verification is wired in. Add a Google
  Search Console `<meta>` verification tag and/or an analytics snippet to
  `templates/_head-assets.html.j2` if/when you want traffic data — note
  this reopens the third-party-request/consent question the font
  self-hosting was solving, so a cookie-consent banner would likely be
  needed alongside it.

## Owner Guides (blog), added Dec 2026
- Content: `content/blog_posts.yaml` (rules block at the top). Templates:
  `templates/blog_post.html.j2` (one page per post, `<slug>.html` at the
  root) and `templates/blog_index.html.j2` (renders `guides.html`).
- `tools/build_site.py` loads the file (`--blog`), exposes `posts` /
  `posts_by_slug`, and the sitemap lists every post with its own date.
- To add a guide: add an entry (newest first, 3 `related` slugs, a
  `service_cta` pointing at the matching service page), run the build and
  `tools/check_seo.py`. Linked from the footer Company column ("Owner Guides").
- Guides answer owner questions and link to service pages; they must not
  target a service page's own search phrase.

## SEO for search engines and AI assistants (added Dec 2026)
- `llms.txt` (from `templates/llms.txt.j2`): plain-text summary of the
  business and every page, for AI assistants (ChatGPT, Claude, Perplexity).
  Regenerated by the build; nothing to edit by hand.
- `robots.txt` allows every crawler, AI search bots included. Do not block
  OAI-SearchBot/GPTBot/PerplexityBot: owners find Keyper through them.
- Homepage schema carries opening hours, languages and `sameAs` profiles
  from `business.opening_hours`, `business.languages` and
  `business.other_profiles` in site_content.yaml. Keep the hours identical
  to the Google Business Profile.
- IndexNow: the key file `9964ba1452828ed3c9a45a1edadee646.txt` sits at the site root. After
  publishing changed pages, ping
  `https://api.indexnow.org/indexnow?url=<page url>&key=9964ba1452828ed3c9a45a1edadee646` (one call per
  URL, or POST a list) so Bing re-crawls within hours. Bing's index feeds
  ChatGPT search.
- Google Search Console: domain property sc-domain:keypermanagement.com.
  Sitemap `sitemap.xml` submitted 1 Dec 2026.

## German pages (Deutsch) and Bing (added Dec 2026)

- German pages live in `content/pages_de.yaml` and render through `templates/landing.html.j2` with `lang: de`. The file's `ui:` block holds the German interface strings (breadcrumb, buttons, FAQ/related headings, CTA, language note).
- Each German page names its English twin in `en_slug` (empty = homepage). The build turns that into `de_alternates`, and `pm.hreflang(...)` in `_page_meta.html.j2` writes `hreflang="en"`, `hreflang="de"` and `x-default` (English) on BOTH pages. English pages with a twin also show a small "Diese Seite auf Deutsch" link; German pages show "English version".
- Current pairs: index ↔ immobilienbetreuung-paphos, holiday-home-management-paphos ↔ ferienhaus-verwaltung-paphos, renovations-paphos ↔ renovierung-paphos, new-build-handover-inspection-paphos ↔ neubau-abnahme-paphos.
- Keep facts identical to the English page. Don't claim German-speaking staff: the team works in English, and the language note says owners are welcome to write in German.
- German `related` must point only at other German pages. The footer "Deutsch" link (Company column) points to immobilienbetreuung-paphos.html so no German page is orphaned.
- German pages are added to sitemap.xml and llms.txt automatically. `tools/check_seo.py` only checks `landing_pages.yaml`; check German word counts by hand (aim for 400+).
- To add a language later, copy this pattern (new YAML file, `lang`, `ui`, alternates map) rather than hard-coding strings in the template.
- Bing Webmaster Tools: connected on 1 Dec 2026 by importing from Google Search Console (Google sign-in, read-only access). Sitemap submitted there. Bing's index also feeds ChatGPT search and Copilot, so after publishing new pages ping IndexNow (GET `https://api.indexnow.org/indexnow?url=<url>&key=<key>` with `mode: 'no-cors'` from a page on the site; a JSON POST from the browser fails CORS).
- Publishing a footer change touches every HTML page: upload in batches of 6 or fewer, and after a commit wait before navigating, or the next upload page can bounce to the repo root.
