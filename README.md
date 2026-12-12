# Do old weather sayings hold up? Eight European sayings on up to 250 years of daily records, with the Julian-calendar twist

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25134257.svg)](https://doi.org/10.5281/zenodo.25134257)

Status: **candidate result, not peer-reviewed.** One blind AI referee round: ACCEPT_WITH_EDITS, nothing fatal; it re-implemented the tests independently and matched every primary number. The edits are applied here ([referee/round1.md](referee/round1.md)).

![Each saying's date against every other date of the year](figures/lore_calendar.png)

Grey band: the middle 95% of ordinary dates. Buchan's told date sits right at the band's edge.

## Question

Europe has weather sayings tied to calendar dates: the Ice Saints (a cold snap on 11–15 May), the Sheep Cold in June, St Swithin (rain on 15 July means 40 days of rain), and others. I asked two things:

1. Is the saying's date special compared with every other date of the year?
2. Many of these sayings are tied to feast days that were fixed under the old Julian calendar. When the calendar changed, the feast kept its name and number but moved 10 days earlier in the season (11 in Britain). If a saying records something real about the season, the signal should sit 10–11 days *after* today's date. That is a prediction you can test. (This assumes the sayings were fixed in the 16th–18th centuries; a medieval origin would mean a shift of 7–9 days. Shifts of +8 to +13 are checked below.)

Single sayings have been tested before: the Ice Saints by MeteoSwiss and meteoblue, St Swithin by the Met Office, Buchan's spells by McIntosh (1953), the January thaw by Godfrey et al. (2002), and 28 Polish proverbs by Matczak et al. (2020). The Julian-date explanation is also old. What is new here is a pre-registered test of eight sayings at once on the longest daily series, with the Julian shift written down as a prediction before looking. Most single-saying results here agree with the earlier work. See [PRIOR_ART.md](PRIOR_ART.md).

## Answer

**None of the eight holds up, on today's date or on the old-calendar date.** After multiple-testing control (Benjamini–Hochberg, 15 tests) no saying's date stands out from the rest of the calendar. The Julian twist is not supported either: the old-calendar dates are no more special than today's (sign-flip p = 0.47).

| Saying | Claim tested | Told date: effect, p | Old-calendar date: effect, p | Verdict |
|---|---|---|---|---|
| Ice Saints | 5 days colder than the 10 days either side | 11–15 May: −0.02 °C, hit 49%, p = 0.58 | 21–25 May: −0.01 °C, p = 0.58 | Not supported |
| Sheep Cold (Schafskälte) | colder than either side | 9–13 Jun: −0.01 °C, p = 0.52 | 19–23 Jun: +0.06 °C, p = 0.25 | Not supported |
| Old wives' summer (Altweibersommer) | 10 days warmer than either side | 22 Sep–1 Oct: −0.04 °C, p = 0.65 | 2–11 Oct: +0.17 °C, hit 55%, p = 0.045 (q = 0.34) | Not supported |
| Christmas thaw (Weihnachtstauwetter) | warmer than either side | 24–29 Dec: +0.09 °C, p = 0.34 | 3–8 Jan: −0.22 °C, p = 0.93 | Not supported |
| Seven Sleepers (Siebenschläfer) | the week's weather persists 7 weeks | 27 Jun: r = 0.28, hit 58%, p = 0.48 | 7 Jul: r = 0.32, hit 62%, p = 0.24 | Not supported (persistence is real, the date is not special) |
| St Swithin | rain on the day, more rain in the next 40 days | 15 Jul: +0.8 wet days, hit 51%, p = 0.54 | 26 Jul: +0.6 wet days, p = 0.70 | Not supported |
| Medardus | rain on the day, more rain in the next 40 days | 8 Jun: +0.3 wet days, p = 0.86 | 18 Jun: +1.3 wet days, p = 0.25 | Not supported |
| Buchan's spells (1869) | 6 cold and 3 warm spells | Buchan's dates: p = 0.028, q = 0.34, hit 50% (frozen rank p = 0.006, q = 0.09) | +11 days (negative control): p = 0.67 | Not supported |

"Effect" is the pooled mean across the four main series, signed so that positive means "as the saying says". "Hit" is the share of years in which the saying came true. p asks whether the saying's date beats the other dates of the year; q is the Benjamini–Hochberg adjusted value. Full numbers are in [results/primary.csv](results/primary.csv) and [results/primary.json](results/primary.json).

Three things that are easy to state:
- **Ice Saints:** across 4 cities and about 250 years each, 11–15 May averages 0.02 °C *warmer* than the 10 days on either side. The 95% interval is about ±0.15 °C if the four cities were independent and ±0.30 °C if they moved together. It comes out colder in about half the years (49%). The per-city numbers run from 0.10 °C colder (Stockholm) to 0.12 °C warmer (Milan) ([results/secondary.json](results/secondary.json)).
- **St Swithin:** in 95 years of England & Wales rainfall (1931–2025), 15 July was wet 50 times. Not once did 36 or more of the next 40 days bring rain; the most was 33 and the average 22. In the four continental series it never happened either.
- **Seven Sleepers:** the week around 7 July does predict the next seven weeks (warmer than usual stays warmer than usual) in 62% of years. But an average day of the year does that 59% of the time, and 62 start dates have a higher hit rate than 7 July. The weather persists; the date is not special.

**Home series.** Pooling London, Prague, Stockholm and Milan could dilute a regional saying, so here are the home series on their own (p against the same series' other dates, from `per_series` in [results/primary.json](results/primary.json)). Ice Saints at Prague-Klementinum: +0.04 °C colder, hit 47%, p = 0.41 (old-calendar: p = 0.26). Sheep Cold at Klementinum: 0.12 °C *warmer*, p = 0.79 (old-calendar: p = 0.33). St Swithin on England & Wales rain: +1.6 wet days, hit 52%, p = 0.50 (old-calendar: p = 0.77). Medardus at Klementinum: +0.2 wet days, p = 0.64; at Milan p = 0.57. None is special at home either.

**The twist test is weak by construction.** With five feast-day sayings, the sign-flip test reaches p < 0.05 only if all five old-calendar dates beat today's (minimum p = 1/32). Two of the five did not. The Christmas thaw is arguably a 20th-century climatological singularity rather than a feast-day saying; without it p = 3/16. Either way, not supported.

## Data

All public, no login.
- Temperature, daily mean: [HadCET](https://www.metoffice.gov.uk/hadobs/hadcet/) 1772–2025 (Met Office, OGL); Prague-Klementinum 1775–2025, Stockholm 1756–2025 and Milan 1763–2017 from [ECA&D](https://www.ecad.eu) blended series (STAID 27, 10, 173). Uppsala (STAID 426, 1840–2025) is a secondary check on Stockholm.
- Rain, daily: [HadEWP](https://www.metoffice.gov.uk/hadobs/hadukp/) England & Wales 1931–2025; ECA&D Prague-Klementinum 1804–2025, Stockholm 1859–2025, Milan 1858–2008; Uppsala 1836–2025 secondary. A wet day is ≥ 1.0 mm.
- ECA&D data: Klein Tank et al. (2002), Int. J. Climatol. 22, 1441–1453. ECA&D's terms allow non-commercial research and education use with acknowledgement; the raw data is not redistributed here. Only quality flag 0 is used.
- HadCET: Parker, Legg & Folland (1992), Int. J. Climatol. 12, 317–342. HadEWP: Alexander & Jones (2001), Atmos. Sci. Lett. 1, 142–150. Contains public sector information licensed under the Open Government Licence v3.0.
- `src/fetch_data.sh` downloads everything. Checksums, download date and the known splices in the long series (Milan's site change in 2009 and end in 2017, Klementinum's 2005–2010 rain gap, Stockholm's source changes, fixed-hour early readings) are in [data/PROVENANCE.md](data/PROVENANCE.md). Level shifts cancel in the window-minus-flanks contrasts.

## Method (frozen before analysis)

[FREEZE.txt](FREEZE.txt) was committed before any outcome data were opened (commit `fcd045a`; only the ECA&D station lists had been read, to pick station IDs). Changes are in [DEVIATIONS.md](DEVIATIONS.md). The git timestamps are local and self-asserted; the first external timestamp is this release.

- **Cold and warm spells** (Ice Saints, Sheep Cold, Old wives' summer, Christmas thaw, Buchan): each year, the mean temperature anomaly over the saying's window minus the mean over the 10 days on each side. Anomalies are from a 3-harmonic seasonal cycle.
- **Persistence** (Seven Sleepers): correlation across years between the 7-day mean around the date and the mean of the next 49 days, after removing a 31-year running mean.
- **Rain** (St Swithin, Medardus): number of wet days in the next 40 days, years with a wet saying day versus a dry one (Welch t).
- **The test:** the same statistic is computed for every date of the year. The saying's date is compared with all dates 16–182 days away. Four series are pooled (Uppsala is left out because it is 70 km from Stockholm).
- **Julian dates:** +10 days for the Central European sayings (the 1582 gap), +11 for St Swithin (Britain switched in 1752). Buchan's spells are from 1869, already on the new calendar, so their +11 shift is a negative control.
- **Bars:** a saying HOLDS if q < 0.05 and it comes true in at least 60% of years. The twist is CONFIRMED if the old-calendar dates beat today's dates across the five feast-day sayings (sign-flip p < 0.05) and at least one saying passes only on its old-calendar date.

## Controls

- **C1, positive control: PASS.** Seven Sleepers persistence exists in all four series (r = 0.21–0.39, true in 59–67% of years; combined p ≈ 3e−13).
- **C2, false singularities (Godfrey et al. 2002): passes for the family, with one mildly optimistic test.** In 1,000 synthetic sets with no features planted, the naive method (find the most extreme 5-day spell in each station's average year, then test it) "finds" a significant singularity 92–98% of the time. The first version of our test, which ranked the saying's date among the other dates, failed this control: nearby dates are correlated, so its extreme tail was too optimistic and a false discovery somewhere in the family came up 13.5% of the time. It was replaced, using synthetic data only, by a z-score of the saying's date against the other dates (DEVIATIONS D1). The amended test gives false positives at 2–9% per saying and a false discovery in the family 5.5% of the time. Seven Sleepers on the told date stays about twice as optimistic as it should be (9–11% instead of 5%) under both versions (DEVIATIONS D4). That bias favours the sayings, so it cannot explain a null. The frozen rank version gives the same verdicts.
- **C3, power.** A 0.5 °C cold spell planted on 11–15 May in every synthetic year is detected (p < 0.05) 100% of the time. At the verdict level, the referee planted spells in the real series: 0.3 °C in every year is not detected after correction, 0.5 °C in every year would be called REAL BUT WEAK (q < 0.05, but true in only 57% of years), and HOLDS needs about 0.75 °C in every year, or 1.5 °C in half the years.

## Secondary checks (descriptive, not used for verdicts)

In [results/secondary.json](results/secondary.json): three periods (before 1900, 1900–1960, 1961–2025), Uppsala in place of Stockholm, Julian shifts of +8 to +13 days, 7- and 15-day flanks, a 0.1 mm wet-day threshold, and a same-season comparison for the persistence and rain sayings. No saying holds in any of them.

In an unplanned pre-1900 split, Buchan's spells reach q = 0.017 (REAL BUT WEAK, hit 51%). They are not significant in 1900–1960 or 1961–2025. This is descriptive only: the split was not frozen, there are about 13 secondary analyses with no adjustment, and the p values are probably somewhat optimistic.

## What this is and isn't

- It tests the sayings as stated, on four long European series. It says nothing about any single place, and not about the Alps, where MeteoSwiss works.
- "Not supported" means the date is not special compared with the rest of the year at this sensitivity. It does not rule out a small effect. A spell of 0.5 °C in every year would have been flagged, and an average Ice Saints cold spell of more than about 0.15–0.3 °C across these four cities is ruled out.
- The written expectations in FREEZE §9 were right except one: I expected the Sheep Cold to show up, and it did not.
- It is not peer-reviewed.

## Reproduce

```
src/fetch_data.sh
python src/run_controls.py      # NSIM=1000, ~8 min
python src/run_primary.py
python src/run_secondary.py
python src/make_figure.py
```
Python 3.14 with numpy, pandas, scipy and matplotlib ([requirements.txt](requirements.txt)).

## Credits

AI agents (Claude) did the analysis; I directed it. The referee was a blind AI referee; no human climatologist has reviewed this. Data from the Met Office Hadley Centre (OGL v3.0) and ECA&D (Klein Tank et al. 2002). Code MIT ([LICENSE](LICENSE)); our text, results and figures CC-BY-4.0 ([LICENSE-CC-BY-4.0](LICENSE-CC-BY-4.0)). The CC licence does not cover the third-party data.
