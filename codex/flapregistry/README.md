# MH370 debris registry, private audit

The [Malaysian Ministry of Transport portal](https://www.mot.gov.my/my/Pages/Aviation/Reports/MH370.aspx) exposed four numbered summaries in this review. The [30 December 2018 update](https://www.mot.gov.my/en/Laporan%20MH%20370/Summary%20of%20Debris%20Recovered%20-%20Updated%2030%20Dec%202018.pdf) gives 32 entries. Of these 21 are at least likely, with 3 confirmed, 7 almost certain, 8 highly likely and 3 likely. The other 11 are unidentifiable. No later official item-level catalogue surfaced on either Ministry index or in the targeted English and Malay searches. This does not rule out subsequent recoveries or unpublished reassessments.

Read registry.csv for the complete item-level data including part, location as printed, date label, precision, nominal day count from 8 March 2014, earliest dated evidence within this set, conflicts, source pages and crosswalk. Dates are local calendar labels with no conversion to a UTC hour. versions.csv preserves all 135 records across five publications. sources.csv gives exact PDF and index URLs, byte counts and SHA256. A letter file corresponds to Safety Investigation Report appendix 1.12 plus that letter. All page numbers are PDF positions starting at one.

## Count history

| Publication | Confirmed | Almost certain | Highly likely | Likely | Unidentifiable | Pending |
|---|---:|---:|---:|---:|---:|---:|
| 14 Oct 2016 | 3 | 5 | 0 | 0 | 1 | 13 |
| 28 Feb 2017 | 3 | 7 | 6 | 2 | 7 | 2 |
| 30 Apr 2017 | 3 | 7 | 8 | 2 | 7 | 0 |
| July 2018 report | 3 | 7 | 8 | 2 | 7 | 0 |
| 30 Dec 2018 | 3 | 7 | 8 | 3 | 11 | 0 |

The [July 2018 report](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=186) matches all 27 classifications in its Tables 1.12A and [2.6A](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=438) against the December update. Dates in the tabular series are unchanged on overlapping items. December added five Madagascar entries, of which only #31 passed the likely threshold. #26 and #27 were still pending in February 2017.

## Timing and geographic interpretation

A find is evidence of presence by a date, conditional on identification. There is no direct first-landfall clock. Unknown prior stranding, transport, rediscovery, delayed reporting, spatial search effort and sampling on the same day can all affect the record. Absence before a find is not measured. The tables give place names and maps, without survey-quality coordinates. No map pin, town center or assumed shore segment was treated as a measured position.

| Item | Site and part | Calendar evidence | Attribution |
|---|---|---|---|
| 1 | Réunion, right flaperon | 29 Jul 2015, day 508 | Confirmed |
| 5 | Rodrigues Island, R1 closet panel | 30 Mar 2016, day 753 | Almost certain |
| 10 | Îlot Bernache, Mauritius, trailing edge of left outboard flap | 8 or around 10 May 2016, days 792 or 794 | Confirmed |
| 8 | Gris Gris, Mauritius, No. 1 fairing tail cone | 24 May 2016, day 808 | Highly likely |
| 11, 12, 15 | Riake, Nosy Boraha, Madagascar, seat trim, wing or stabilizer panel, right trailing edge | 6 Jun 2016, day 821 | Highly likely, likely, highly likely |
| 16, 18 | Antsiraka, Madagascar, interior panel and right forward nose gear door | 12 Jun 2016, day 827 | Almost certain, highly likely |
| 19 | Pemba, Tanzania, inboard section of right outboard flap | 20 or 21 Jun 2016, days 835 or 836, see early statement below | Confirmed |
| 31 | Sandravinany, Madagascar, floor panel | Late 2016 to late 2017, no daily value | Likely |

- Rodrigues is separately identifiable geographically although the catalogue groups it under Mauritius. #1 retains Saint-Denis as printed. The French flaperon appendix A-2 p4 supports island-level use. A secondary [Reuters account](https://www.latribune.fr/depeches/reuters/KCN0R31R7/le-debris-decouvert-a-la-reunion-appartient-au-boeing-du-mh370.html) places the beach at Saint-André. This flags a geolocation conflict only. It was excluded from the primary data.
- The [ATSB amended examination](https://www.atsb.gov.au/sites/default/files/media/5773386/debris-examination-update-2_amended.pdf#page=3) for #4, also in C.pdf pp3 and 5, identifies a dated 23 Dec 2015 beach photograph 90 days before the nominal 22 Mar 2016 Mossel Bay discovery. Thus the first documented mainland evidence in the likely+ set is day 655, four days before #2 in Mozambique. Even a dated picture cannot establish first beaching.
- For #10 the report [narrative p205](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=205) says 8 May. The summary tables say 10 May. [ATSB Update 5](https://www.atsb.gov.au/sites/default/files/media/5773388/debris-examination-update-5_amended.pdf#page=3), H.pdf p3, qualifies this as approximate. The 7 Oct 2016 ministerial announcement confirms the part via line 404. That is an announcement date only.
- #19 uses 20 Jun from the table and O.pdf p3, versus 21 Jun in [narrative p209](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf#page=209). A separate [joint ATSB release](https://www.atsb.gov.au/statements/2022/joint-media-release-further-aircraft-debris-examined-part-mh370-investigation) said 23 Jun, day 838. The latter web-only discrepancy is outside the pinned table and narrative columns. These dates are alternative reports, not a confidence interval.
- #13 and #14 are unidentified. Narrative p207 gives 6 June vs 12 June in the tables and appendices K and L. #24 is a single table entry covering **two** unassigned fragments near Sainte Luce, reportedly washed up in February 2016, delivered 12 Sep 2016 (T.pdf p3). Exclude them. #2 and #27 are different segments of the same No. 7 fairing design, rear movable and fixed forward respectively (report p213). They are not duplicate finds.
- All five [ATSB examination updates](https://www.atsb.gov.au/investigations/ae-2014-054) are pinned through the Ministry appendices B, C, O, T and H in update order. ATSB numbered parts 1–6 correspond to Malaysian entries 2, 3, 4, 5, 19 and 10. Direct ATSB downloads timed out here. Ministry-hosted copies contain the ATSB report texts and their amendment dates. External web-only caveats are not replayed.

## Independence check

Ten attribution discussions explicitly use agreement with drift modeling. They are #7, #8, #9, #11, #12, #15, #18, #20, #26 and #27. See E pp4–5, F p4, G p7, I pp3–4, J pp3–4, N pp4–5, P pp3–4, V pp6–7, W pp7–9. Attribution to a 777 is separate from attribution to this flight. Holding these out avoids directly validating a related drift model using labels partly selected by that model. The site and part observations still exist. For #31 the attribution procedure was unavailable. Absence of explicit drift-path language does not establish independence, particularly when evaluating a model fitted to these finds.

Use the three confirmed items as a strict subset and add the seven almost-certain items separately. Keep the remaining eleven for sensitivity. Only 20 likely+ rows have nominal daily labels. Collapsing repeated same-place and date labels gives 17 groups, including just two for Madagascar. This is not an estimate of 17 independent trajectories. Different drag, buoyancy and exposure among parts limit common-model comparisons.

## Reproduction and controls

Run `sh replay.sh` in a clean sibling clone, sharing ../raw and ../env. Python with PyMuPDF 1.28.2, pypdf 7.3.1, beautifulsoup4 4.15.0 and requests 2.34.2. For missing raw files `../env/bin/python -B verify.py --fetch` attempts original URLs. The site may change HTML session fields. The exact 43 source snapshots remain local and are required for the full fingerprint check.

Two independent PDF libraries recover the same 32 update records by geometric tables and linear text. PyMuPDF also checks all versions, report table and prose, and every cited drift appendix. The second reader checks the four discrepant prose dates. Early loose validation missed case-only changes and swapping #13 with #14 because their tabular fields are identical. Case-sensitive checks and positional IDs now reject both, with regression tests. 4,096 seeded single-field substitutions rejected and 4,096 spacing controls passed. These tests check transcription, not scientific certainty. Images embedded in reports are not OCR evidence here.
