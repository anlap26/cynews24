# Real estate & property guides: architecture, keyword clusters and the first 10 guides

Written 3 December 2026. Companion files:

- Template code: `source/build.py` (section "Real estate & property guides"), standalone copy `docs/templates/real-estate-guide.html` (regenerate with `cd source && python3 make_property_template.py`).
- Sample guide: `source/content/articles/cyprus-vat-on-new-property.json` (en/ru/el).
- Tests: `source/test_property_guides.py`.
- General rules still apply: `docs/NEWS-SEO.md` (titles, descriptions, hreflang, sitemaps, internal links, no source links on the page) and `AGENTS.md`.

## 1. Architecture

The section has two halves that already exist in the build and are now joined:

| Half | What it is | URL | Built by |
|---|---|---|---|
| News stream | Market, laws, rates, planning, prices. `cat: "real-estate"`, no `guide` flag. NewsArticle, goes to `news-sitemap.xml`, posted to Telegram/Facebook. | `/{l}/real-estate/` (category page, listings on top) and `/{l}/<slug>/` | `page_cat(l, "real-estate")` |
| Evergreen guides | Buying, title deeds, VAT/fees/taxes, renting, the four cities, new-build projects. `cat: "real-estate"`, `guide: true`, `template: "property"`. Article, not in the news sitemap, never auto-posted. | Hub `/{l}/real-estate/guides/`, pages at `/{l}/<slug>/` | `page_property_hub(l)`, `page_article` |

Why guides keep flat URLs (`/{l}/<slug>/`) rather than `/{l}/real-estate/guides/<slug>/`: every existing article, guide, hreflang cluster, sitemap entry, Telegram/Facebook state key and redirect on the site is keyed on the flat slug. Moving 20+ indexed property pages would cost redirects and re-crawl for no ranking gain. The hierarchy is expressed in the breadcrumb and the hub instead.

### URL map

```
/{l}/real-estate/                      category: listings, news stream, link to the hub, guide cards
/{l}/real-estate/guides/               HUB: clusters → one target page each, latest news, calculators
/{l}/real-estate/<listing-id>/         property listings (data/properties.json); id "guides" is refused by the build
/{l}/<guide-slug>/                     evergreen guide (template "property")
/{l}/<news-slug>/                      news item, cat "real-estate"
/{l}/guides/                           all-site guides index (property group links the same guides)
/{l}/relocation/                       relocation hub ("Healthcare, driving and a home" links buying/renting)
```

`{l}` is `en`, `ru`, `el`. English is x-default (unchanged rule).

### Breadcrumbs

- Property guide: **Home › Real estate › Property guides** › (title). Both the visible `nav.crumb` and `BreadcrumbList` JSON-LD.
- Hub: Home › Real estate › Property guides.
- News: Home › Real estate (unchanged).
- Other guides: Home › Guides (unchanged).

### Category and tag logic

- `cat` stays the single category (`real-estate`). News vs guide is decided by `guide: true`, never by a tag.
- `template: "property"` switches on the guide layout; the build refuses it without `guide: true`.
- `cluster` (`buying`, `title-deeds`, `taxes-fees`, `renting`, `cities`, `projects`) is documentation of where the page belongs; the hub order itself is `PROPERTY_CLUSTERS` in build.py (same pattern as `GUIDE_GROUPS` and `RELOCATION_GROUPS`). One slug sits in one cluster.
- `kw` are visible tags and `keywords` in JSON-LD; they do not create tag pages (no thin tag archives).
- `related` lists curated slugs (guides first, then news); the build fills the "Related guides & news" block up to three cards with the newest real-estate news.
- `calculators` lists keys of `RE_CALCULATORS` (MyCyTax pages, URLs checked 200 in en/ru/el on 3 Dec 2026). An unknown key or related slug stops the build.

### Hubs and internal links

- `/{l}/real-estate/` → one line link to the hub, and the guide cards heading now points at the hub.
- Hub → every cluster page, latest six real-estate news, calculator block.
- Each guide → hub + category in the related block, ≥3 body links (NEWS-SEO §8), calculators block, related cards.
- `GUIDE_GROUPS["property"]` and `RELOCATION_GROUPS["daily"]` keep listing the buying/renting guides.
- Sitemap: hub at priority 0.8 with hreflang for all three languages; guide lastmod = `updated`.

### AdSense

Config: `source/adsense.json` (`client` and a unit ID per named slot: `re-top`, `re-mid`, `re-end` on a guide; `re-hub-1`, `re-hub-2` on the hub). `ad_slot()` always writes an `<!-- ADSENSE_SLOT -->` marker in that order (after the key-figures box, between steps and mistakes, before the related block; two on the hub). A visible unit with reserved min-height (280px, 250px on phones) is rendered only when the client is a real `ca-pub-…` value and the slot has a numeric unit ID. Empty strings and `#` placeholders stay off, so an unfinished config cannot show a grey box or reserve height.

## 2. Keyword clusters (one target page each)

Demand signals are Google autocomplete suggestions collected on 3 December 2026 (suggestqueries.google.com, raw file kept outside the repo). They show what people type, not how many: **no search volumes were available; any ranking of clusters by size below is an estimate** based on how many distinct suggestions each seed returned.

| Cluster | EN primary queries (autocomplete) | RU branch | EL (hreflang) | Target page (one) | Status |
|---|---|---|---|---|---|
| Buying (general) | buying property in cyprus; … fees; … problems; … from uk; is buying property in cyprus a good investment | купить недвижимость на кипре; недвижимость на кипре плюсы и минусы | ακίνητα κύπρος αγορά | `buying-property-cyprus` | exists (en only) |
| Buying as foreigner / non-EU | buying property in cyprus as a foreigner; can foreigners buy property in cyprus; buy property in cyprus and get residency | недвижимость на кипре для россиян; купить недвижимость на кипре для внж | — | `buying-property-cyprus-foreigner` | exists (ru, en) → upgrade to template (#4) |
| Title deeds | cyprus title deeds; title deed search cyprus; cyprus property without title deeds; buying property in cyprus without title deeds; cyprus land registry title deeds online | титул на кипре; что такое титул на кипре | τίτλος ιδιοκτησίας κύπρος | `cyprus-title-deeds-check` | planned (#1) |
| VAT on new property | cyprus vat on property; cyprus vat on new property; 5 vat on property cyprus; cyprus 5 vat first time buyers; how much is vat on property in cyprus; vat on resale property cyprus | ндс на недвижимость кипр | φπα 5 για πρώτη κατοικία | `cyprus-vat-on-new-property` | **published in this PR** (#2) |
| Transfer fees & stamp duty | cyprus transfer fees (calculator); transfer fees cyprus 2026; cyprus land registry transfer fees; cyprus stamp duty abolished; cyprus stamp duty 2026; does cyprus have stamp duty | — (no RU suggestions; use "сбор за переоформление", "гербовый сбор") | τέλη μεταβίβασης ακινήτου κύπρος | `cyprus-transfer-fees-2026` | planned (#3) |
| Rental contract | rental agreement cyprus (pdf/template); tenancy agreement cyprus | договор аренды на кипре | — | `rental-agreement-cyprus-checklist` | planned (#5) |
| Renting (general) | renting in cyprus; renting in cyprus long term; rent in cyprus limassol/paphos/larnaca | аренда квартиры на кипре (на длительный срок; цена) | — | `renting-in-cyprus` | exists (ru, en) |
| Rent prices / costs | how much is rent in cyprus | сколько стоит аренда квартиры на кипре; аренда квартиры на кипре цена | — | `renting-apartment-cyprus` | exists (en) — re-angle to prices/costs (see §3) |
| City comparison (buyers) | limassol vs paphos; limassol or larnaca which is better; paphos vs larnaca; limassol vs larnaca vs paphos | ларнака или лимассол (для жизни); лимассол или пафос | — | `limassol-vs-paphos-vs-larnaca-nicosia` | planned (#6) |
| Where to live (lifestyle) | best place to live in cyprus (for expats/families/retirees); best area to live in cyprus | — | — | `best-areas-to-live-cyprus` | exists (en) |
| Selling / capital gains | cyprus capital gains tax on property; capital gains tax on selling property in cyprus | — | — | `cyprus-capital-gains-tax-property` | exists (ru, en, el; 4 Dec 2026) |
| Mortgage | cyprus mortgage for foreigners; … for non residents; getting a mortgage in cyprus | ипотека на кипре (для иностранцев; калькулятор; для россиян; с внж) | — | `cyprus-mortgage-for-foreigners` | planned (#8) |
| Annual property taxes | cyprus property tax; immovable property tax cyprus abolished; cyprus property tax rate | налог на недвижимость кипр; ежегодный налог на недвижимость на кипре; есть ли налог на недвижимость на кипре | — | `cyprus-property-tax-2026` | planned (#9) |
| Off-plan | off plan property cyprus | купить недвижимость на кипре недорого от застройщика | — | `off-plan-property-cyprus` | planned (#10) |
| Market news | cyprus property prices (graph, increase, index); cyprus property market (trends, outlook, statistics) | недвижимость на кипре цены | — | news stream `/{l}/real-estate/` + dated news (e.g. `rics-property-prices-q3-2026`) | news, not a guide |

Not ours: queries with "north cyprus / северный кипр" (different legal system; the site does not cover it), football ("limassol vs larnaca prediction"), holiday intent ("limassol or paphos for holiday" belongs to `where-to-stay-in-cyprus`).

Estimated relative size (estimate, from autocomplete breadth only): buying general ≈ renting general > VAT/fees > title deeds ≈ mortgage RU > city comparison > rental contract > capital gains > off-plan.

## 3. Cannibalisation map

| Overlap | Decision |
|---|---|
| `buying-property-cyprus` (en) vs `buying-property-cyprus-foreigner` (ru, en) | General buying + "fees" queries → `buying-property-cyprus`. "as a foreigner / non-EU / can foreigners buy" → `buying-property-cyprus-foreigner`. Title/H1 of the latter to be reworded around "non-EU" in #4. |
| Both buying guides vs the new VAT guide | Both already mention VAT in one line; "vat on property" queries go to `cyprus-vat-on-new-property`. The buying guides keep a one-line summary and should link to the VAT guide (small edit, next PR). |
| Buying guides vs planned transfer-fees guide (#3) | Same pattern: fee bands stay one line in the buying guides; the full rules and 2026 stamp duty repeal live in #3. |
| `renting-in-cyprus` (ru, en) vs `renting-apartment-cyprus` (en) | Both target "renting in Cyprus". Keep `renting-in-cyprus` as the general target (matches the slug and has RU). Re-angle `renting-apartment-cyprus` to "rent prices and monthly costs" (title change only, nothing deleted). The contract checklist (#5) takes "rental agreement / tenancy agreement". |
| `best-areas-to-live-cyprus` vs city comparison (#6) vs `where-to-stay-in-cyprus` | Lifestyle "best place to live" → `best-areas-to-live-cyprus`; "X vs Y" and buying by city → #6; holidays → `where-to-stay-in-cyprus`. #6 links to both. |
| BBF/project reviews | Brand queries only ("one limassol", "yoo limassol"); they sit in the `projects` cluster and do not target generic queries. |
| `cyprus-taxes-for-individuals` vs #7/#9 | Income tax/residency stays there; property-specific tax goes to #7 (selling) and #9 (owning). |

## 4. The first 10 guides

All titles are ≤ 60 characters with the keyword first (lengths counted). The H1 may be longer and more natural (template field `h1`). Each uses the property template: key figures, explanation, steps, mistakes, MyCyTax block, 3–4 FAQ, related. Facts must come from an official or authoritative Cyprus source checked when writing; sources stay in the PR, not on the page.

| # | Slug | Title (chars) | H1 | Meta description (chars) | Target queries (autocomplete, 3 Dec 2026) | MyCyTax | Status |
|---|---|---|---|---|---|---|---|
| 1 | `cyprus-title-deeds-check` | Cyprus title deeds: how to check them before you buy (52) | Title deeds in Cyprus: what to check at the Land Registry before you pay | Cyprus title deeds explained: separate title or not, the search certificate, mortgages and memos, and depositing the contract before you pay a deposit. (151) | cyprus title deeds; title deed search cyprus; cyprus property without title deeds; титул на кипре; что такое титул на кипре; τίτλος ιδιοκτησίας κύπρος | Guide title-deeds; buying-checklist; purchase-costs | planned |
| 2 | `cyprus-vat-on-new-property` | Cyprus VAT on new property: 5% or 19% in 2026 (45) | Cyprus VAT on new property: when you pay 5% and when 19% | Cyprus VAT on new property in 2026: who gets 5% instead of 19%, the 130 m², €350,000 and €475,000 limits, the 1 September change, and why no transfer fee. (154) | cyprus vat on property; cyprus vat on new property; 5 vat on property cyprus; cyprus 5 vat first time buyers; ндс на недвижимость кипр; φπα 5 για πρώτη κατοικία | vat; purchase-costs; transfer-fees | PUBLISHED (en/ru/el) |
| 3 | `cyprus-transfer-fees-2026` | Cyprus transfer fees 2026: rates, 50% cut and stamp duty (56) | Cyprus property transfer fees in 2026, and why stamp duty is gone | Cyprus transfer fees in 2026: the 3%, 5% and 8% bands, the 50% reduction, no fee when VAT is paid, and the end of stamp duty from 1 January 2026. (145) | cyprus transfer fees; transfer fees cyprus 2026; cyprus land registry transfer fees; cyprus stamp duty abolished; cyprus stamp duty 2026; τέλη μεταβίβασης ακινήτου κύπρος | transfer-fees; stamp-duty; purchase-costs | planned |
| 4 | `buying-property-cyprus-foreigner` | Buying property in Cyprus as a non-EU citizen: 2026 rules (57) | Buying property in Cyprus from outside the EU: the permit and the steps | Buying property in Cyprus as a non-EU citizen: who needs the permit to acquire, what you may buy, the order of steps, and what residency is not. (144) | buying property in cyprus as a foreigner; can foreigners buy property in cyprus; buy property in cyprus and get residency; недвижимость на кипре для россиян; купить недвижимость на кипре для внж | Guide buying-as-a-foreigner; purchase-costs; compare-countries | upgrade existing slug |
| 5 | `rental-agreement-cyprus-checklist` | Rental agreement in Cyprus: checklist before you sign (53) | Rental agreement in Cyprus: what the lease must say before you sign | A rental agreement checklist for Cyprus: rent, deposit, inventory, utilities, repairs, notice and ending the lease, and what changed for leases in 2026. (152) | rental agreement cyprus; tenancy agreement cyprus; rental agreement cyprus template; договор аренды на кипре | rental-yield; guide renting-out | planned |
| 6 | `limassol-vs-paphos-vs-larnaca-nicosia` | Limassol vs Paphos vs Larnaca vs Nicosia: where to buy (54) | Limassol, Paphos, Larnaca or Nicosia: the four cities compared for buyers | Limassol vs Paphos vs Larnaca vs Nicosia for buyers: published prices and rents, schools, airports and jobs, and which city suits which household. (146) | limassol vs paphos; limassol or larnaca which is better; paphos vs larnaca; limassol vs larnaca vs paphos; ларнака или лимассол для жизни; лимассол или пафос | purchase-costs; rental-yield; mortgage | planned |
| 7 | `cyprus-capital-gains-tax-property` | Cyprus capital gains tax on property: rate and exemptions (57) | Capital gains tax when you sell property in Cyprus | Cyprus capital gains tax on property: the rate, the lifetime exemptions, inflation relief, who is exempt, and what to file when you sell. (137) | cyprus capital gains tax on property; capital gains tax on selling property in cyprus; how much is capital gains tax in cyprus | capital-gains; guide selling-and-taxes | published 4 Dec 2026 |
| 8 | `cyprus-mortgage-for-foreigners` | Cyprus mortgage for foreigners: rates, deposit, documents (57) | A mortgage in Cyprus for foreigners and non-residents | Cyprus mortgage for foreigners and non-residents: which banks lend, the deposit asked, published average rates, documents and the order of steps. (145) | cyprus mortgage for foreigners; cyprus mortgage for non residents; getting a mortgage in cyprus; ипотека на кипре для иностранцев; ипотека на кипре калькулятор | mortgage; purchase-costs | planned |
| 9 | `cyprus-property-tax-2026` | Cyprus property tax 2026: what owners pay every year (52) | Property tax in Cyprus: what an owner pays each year in 2026 | Cyprus property tax in 2026: whether an annual immovable property tax still exists, municipal and sewerage charges, and what owners actually pay. (145) | cyprus property tax; immovable property tax cyprus abolished; cyprus property tax rate; налог на недвижимость кипр; ежегодный налог на недвижимость на кипре | guide taxes-overview; rental-yield | planned |
| 10 | `off-plan-property-cyprus` | Off-plan property in Cyprus: contracts, payments, risks (55) | Buying off-plan in Cyprus: the contract, stage payments and the risks | Off-plan property in Cyprus: the sale contract, stage payments, bank guarantees, depositing the contract, VAT on a new build and delivery delays. (145) | off plan property cyprus; buying property in cyprus without title deeds; купить недвижимость на кипре от застройщика | guide off-plan; vat; purchase-costs | planned |

### Outlines

1. **Title deeds check** — What a title deed is and who issues it (DLS) · Separate title vs no separate title · Search certificate and encumbrances (mortgages, memos) · Depositing the sale contract at the Land Registry (specific performance) · Planning/building permit and certificate of final approval · Steps · Mistakes · FAQ. Verify with DLS forms and fees before writing.
2. **VAT 5% vs 19%** — published (see the page).
3. **Transfer fees 2026** — Who pays and when · Bands 3/5/8% · 50% reduction and when it does not apply (lender sales, Part VI/VIA) · No fee where VAT is charged · Joint names and gifts · Stamp duty repealed from 1 Jan 2026 (Law 239(I)/2025), old rules for documents signed by 31 Dec 2025 · Steps · Mistakes · FAQ.
4. **Buying as a non-EU citizen** (upgrade of `buying-property-cyprus-foreigner`) — Who needs permission (Cap 109, District Office) · What can be bought (one home, land limits — verify) · EU/EEA buyers · Order of steps · Residency is separate · Mistakes · FAQ.
5. **Rental contract checklist** — What a Cyprus lease must say · Deposit, inventory, utilities in whose name · Registration/stamp duty no longer applies from 2026 · Ending a lease, Rent Control Law areas (verify) · Checklist · Mistakes · FAQ.
6. **City comparison** — Prices (RICS/CBC/DLS data, dated), rents, schools, airports, jobs · Limassol · Larnaca · Paphos · Nicosia · Table · Who each suits · Mistakes · FAQ.
7. **Capital gains tax on property** — 20% CGT, lifetime exemptions, inflation indexation, who is exempt (verify with Tax Department) · Steps on sale · Mistakes · FAQ.
8. **Mortgage for foreigners** — Banks, LTV for non-residents, rates (CBC data, dated), documents · Steps · Mistakes · FAQ.
9. **Annual property tax** — Immovable property tax abolished from 2017 (verify), municipal/sewage fees, what owners pay each year · Mistakes · FAQ.
10. **Off-plan property** — Contract and stage payments, bank guarantees, depositing the contract, VAT on off-plan, delivery and permits · Mistakes · FAQ.

## 5. Facts in the sample guide and how they were checked

- Tax Department page "Φ.Π.Α. και Ακίνητη Ιδιοκτησία" (gov.cy/mof-tax): 5% conditions (130 m², €350,000, €475,000, 190 m², large families +15 m² per child beyond three, disability 190 m² up to €475,000), eligible person, 1 Sept 2026 definitions of first establishment and first use (18 months), pre-1 May 2004 permit exclusion, transitional 200 m² rule (permit by 31 Oct 2023, declaration by 15 Jun 2026; Commissioner may examine until 31 Dec 2026; announcement 4 May 2026), TFA-only application before possession, renovation 5%.
- Department of Lands and Surveys, sale/exchange fee page and gov.cy calculator page: 3/5/8% bands, no fee where VAT is charged (VAT certificate), 50% reduction otherwise.
- Tax Department announcement (8 Jan 2026) and Law 239(I)/2025: stamp duty repealed from 1 Jan 2026; documents signed by at least one party by 31 Dec 2025 stay under the old rules.
- Not stated because not verified: the exact apportionment method when a home exceeds 130 m² (Circular 11/2023 has examples; the page sends readers to the calculators instead), any clawback if the home stops being the main residence, and how the 1 Sept 2026 definitions apply to a specific unit.

## 6. Social posting

Property guides carry `guide: true`, which `telegram_post.py` and `facebook_post.py` already skip. As a second lock, `cyprus-vat-on-new-property` is seeded with status `seeded` in `source/content/telegram-posted.json` (en, ru) and `source/content/facebook-posted.json`. Do the same for each new guide.

## 7. Adding a property guide (checklist)

1. Copy `cyprus-vat-on-new-property.json`; set `slug`, `date`, `updated`, `img` (credits.json key, ≥1200 px), `cluster`, `calculators`, `related`.
2. Per language: `title` ≤ 60, `desc` 110–175, `h1`, `lede`, `alt`, `kw`, `quick`, `body` with ≥3 internal links to pages that exist in that language, `steps` (≥2), `mistakes` (≥2), `faq` (3–4). No `sources`.
3. Add the slug to its `PROPERTY_CLUSTERS` entry (and `GUIDE_GROUPS["property"]` if it should appear on /guides/).
4. Seed both social state files with `seeded`.
5. `cd source && python3 -m unittest discover -s . -p 'test_*.py'`, then a full build.
