# Expat practical guides: queue (CyNews24, Cyprus)

Picked up by the daily-seo-boost routine (14:00 Asia/Nicosia). One topic = one JSON in source/content/articles/ (guide: true), ru + en (+ el), added to the "practical" group in GUIDE_GROUPS and RELOCATION_GROUPS in source/build.py. Tick items here in the same commit.

## Rules (from Kelli, 6 Dec 2026)
- Short answer + table at the top, 4 FAQ, sources with URLs, «Проверяйте актуально», related slugs (same language block «Читайте также» is automatic).
- Only verified facts with official sources; no invented phones, addresses, clinics or names.
- Russian-speaking doctor / paediatrician / lawyer pages are allowed.
- Don't duplicate existing guides (gesy-healthcare-cyprus, driving-license-car-cyprus, renting-apartment-cyprus, opening-bank-account-cyprus, esim-mobile-data-cyprus, cyprus-pink-slip-visitor-visa, schools-kindergartens-cyprus …) — link to them.
- Generator used for the first batch: /workspace/expat-practical/cy_gen.py (table rows and "- " list items in one block).
- Commit as anlap26 with [skip-social]; pull --rebase; never force-push. CI "Build site" rebuilds. Verify 200 + sitemap, resubmit sitemap in GSC.

## Done (6 Dec 2026, commit cc326506)
- [x] night-pharmacies-cyprus
- [x] ambulance-emergency-numbers-cyprus
- [x] a-and-e-hospitals-cyprus-night
- [x] paediatrician-cyprus
- [x] russian-speaking-doctor-cyprus
- [x] lawyer-cyprus
- [x] embassies-consulates-cyprus
- [x] passport-renewal-cyprus
- [x] cyprus-citizenship-naturalisation (M127)

## Remaining
- [ ] Greek (el) translations of the 9 pages above (el is noindex until translated)
  - [ ] night-pharmacies-cyprus
  - [ ] ambulance-emergency-numbers-cyprus
  - [ ] a-and-e-hospitals-cyprus-night
  - [ ] paediatrician-cyprus
  - [ ] russian-speaking-doctor-cyprus
  - [ ] lawyer-cyprus
  - [ ] embassies-consulates-cyprus
  - [ ] passport-renewal-cyprus
  - [ ] cyprus-citizenship-naturalisation
- [x] car-insurance-cyprus (17 Dec 2026): dedicated page (Law 96(I)/2000, Motor Insurers' Fund mif.org.cy, third-party minimums, Green Card for driving to the north/abroad); link driving-license-car-cyprus
- [x] days-of-stay-overstay-cyprus (17 Dec 2026): 90/180 for visa-free visitors (national rule, Cyprus not in Schengen), overstay consequences (official source only)
- [x] visa-extension-cyprus (17 Dec 2026, covered inside days-of-stay-overstay-cyprus instead of a separate thin page): extending a visitor stay / switching to a permit at the Civil Registry and Migration Department
- [ ] duty pharmacy city pages (keyword pages): Limassol, Nicosia, Larnaca, Paphos — only if they add the district's real rota link and hours
- [ ] embassies: add Belarus / Kazakhstan / other CIS missions only after verifying on their MFA sites (some cover Cyprus from Athens)

Pages remaining: 9 translations + 3 new topics + 4 optional city pages = 16.
