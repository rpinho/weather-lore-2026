# Referee report: "Do old weather sayings hold up? Eight European sayings on up to 250 years of daily records, with the Julian-calendar twist"

Referee: independent, blind. I audited only the bundle in `./`. All my scripts and outputs are in `./_referee_audit/`:
`scripts/reimpl.py` (re-implementation from FREEZE.txt alone), `scripts/cmp_curves.py`, `scripts/data_qc.py`, `scripts/data_qc2.py`, `scripts/checks3.py` (pre-1900 Buchan, Seven Sleepers ranks), `scripts/power_real.py` (injection into the real series), `scripts/c2_both.py` (300 synthetic sets, rank and Gaussian p on the same draws). Results: `reimpl.json`, `power_real.json`, `c2_both.json`/`.log`.

---

## 1. Executive assessment

**What holds up**
- **The headline null reproduces exactly.** I re-implemented the frozen definitions from FREEZE.txt without using `src/`. I got the same pooled Z, hit rates, effects, rank p and Gaussian p for all 16 rows of `results/primary.csv`, to 3–4 decimals. No saying reaches BH q < 0.05. "0 of 8 hold" is correct.
- **The null does not depend on the D1 deviation.** With the frozen rank p, the smallest p is Buchan at 0.006, which gives BH q = 0.090 and Holm 0.090. The verdicts are identical. D1 made the closest-to-significant result (Buchan) *less* significant, so it cannot have been chosen to manufacture a positive result.
- **The null is also robust to the choice of null.** A plain one-sample reading of the station Z values gives nothing either: Ice Saints G pooled Z = −0.18 (the wrong sign), and Buchan's mean Z of 0.46 over 9 spells gives z ≈ 1.4. My injection into the real series shows the design is sensitive. A cold spell of about 0.4–0.5 °C in every year on 11–15 May would reach q < 0.05. The pooled Ice Saints contrast is −0.015 °C with a standard error of about 0.08–0.10 °C, so a mean Ice Saints cold anomaly larger than about 0.2 °C across these four series is effectively ruled out. That is a strong, useful negative result.
- **The pre-registration is real in substance.** FREEZE.txt (commit `fcd045a`) contains no analysis code or results, and every analysis file arrives in later commits. The written expectations are recorded (E2, "Schafskälte holds or is real but weak", was wrong, which is a mark of honesty). The deviations are logged.
- **The data handling is careful:** ECA&D Q=0 only, units of 0.1, 29 Feb dropped, 2026 excluded, all series Gregorian over the periods used.

**What fails or is overstated (none of it overturns the main claim)**
1. **The C2b "PASS" after D1 is fragile and overstated.** On the same 300 synthetic draws, the Gaussian p (D1) gives a Seven Sleepers G false-positive rate of **0.113**, against 0.103 for the frozen rank p. D1 fixes the any-BH-discovery rate (0.050 against 0.093) but **not** the Seven Sleepers G anti-conservatism that DEVIATIONS cites as the motivation. The reported 0.090 at n = 1000 sits exactly on the inclusive upper edge of a band that was designed for n = 200. Pooled over 1,300 sets the rate is about 0.095, which is outside the band. Raising n while keeping the n = 200 band is a second, unflagged loosening of the criterion. Anti-conservatism favours the sayings, so the null verdicts survive, but "C2: PASS after one fix" is not an accurate summary.
2. **The power claim (C3) is measured at the wrong level.** C3 counts uncorrected p < 0.05 on the Ice Saints curve alone. At the actual verdict level (BH within the 15-test family, and hit rate ≥ 0.60), my real-data injection gives:
   - **−0.5 °C in every year → REAL BUT WEAK** (hit 0.57), not HOLDS.
   - **−1.0 °C in half the years → REAL BUT WEAK** (hit 0.57).
   - HOLDS needs about −0.75 °C in every year, or −1.5 °C in half the years.

   The README line "the power control shows we would see a 0.5 °C spell" is true only for *detection*, not for the HOLDS verdict.
3. **README wording errors:**
   - "The frozen test gave false positives at 2–9%" describes the *amended* test, not the frozen one.
   - Buchan "pass[es] in the pre-1900 data" overstates an unplanned, unadjusted split; it reached REAL BUT WEAK, not HOLDS.
   - "121 start dates do better than 7 July" counts the *correlation* r, while the sentence before it is about the *hit rate*. Only 62 dates have a higher hit rate, and only 105 of the 121 lie outside the ±15-day exclusion.
   - The frozen rank p for Buchan (0.006) is not shown in the README.
4. **The Julian twist test is nearly powerless and contains one questionable member.** With 5 sayings, p < 0.05 needs *all five* D > 0 (p = 1/32). One negative D already gives p ≥ 2/32. The Christmas thaw (Weihnachtstauwetter) is a 20th-century climatological singularity, not a Julian-era feast saying. It supplies the largest negative D (−1.51). Dropping it gives p = 3/16, which is still not significant but less flatly null. The README describes the test fairly in outline but not its limited power.
5. **PRIOR_ART.md is unfinished.** It still says "to be extended before release". It misses:
   - Lamb (1950, QJRMS) on British singularities.
   - McIntosh (1953, QJRMS), which tested Buchan spells on about 150 years of Edinburgh data.
   - The classical German singularity literature (Schmauß, Baur, Flohn & Hess).
   - Matczak et al. (2020, *Weather, Climate and Society*), which verified 28 Polish proverbs on station data.
   - The MeteoSwiss page's own discussion of the Gregorian shift (it places the Ice Saints at 19–23 May).
   - DWD's statement that the Siebenschläfer period is 27 Jun–~8 Jul.

   The Julian-shift *idea* is well known. What is new is pre-registering it as a test across several sayings.
6. **Release hygiene:**
   - `README.md.cuts` (personal process notes naming the author's other repositories) is deleted at HEAD but remains in git history (commit `a70d1ec`).
   - There is no LICENSE file, although the README declares MIT and CC-BY-4.0.
   - The OGL attribution statement for HadCET/HadEWP is missing.
   - The ECA&D files' "non-commercial research and education" terms are not stated.
   - No checksums or download dates are recorded for the raw files, which are updated continuously.

**Overall:** the scientific conclusion (no saying's date is special, and no Julian-shift signal) is correct, reproducible and robust. The fixes needed are to the reporting of the controls, the power framing, the README wording, the prior art and release hygiene. None is fatal.

---

## 2. Detailed audit

### (a) Pre-registration and D1

**Timeline (git log, local self-asserted timestamps, 2026-12-12):**

| Time | Commit | Contents |
|---|---|---|
| 13:04 | FREEZE `fcd045a` | FREEZE.txt, PRIOR_ART.md, ECA&D station lists only |
| 13:17 | `a95fcdb` | all core code (lore, load, family, synth, run_controls), the control results, DEVIATIONS.md |
| 13:20 | `a70d1ec` | run_primary, run_secondary, primary and secondary results, figure, README |

- **Ordering.** Code and results come after the freeze, as claimed. Git cannot show that the rank-p C2 run and the D1 decision came before any real primary statistic was computed, because both control runs and D1 are in one commit, three minutes before the primary commit. The 13-minute gap between freeze and controls is also short: it has to cover about 660 lines of code plus a 200-set and a 1,000-set simulation (about 10 minutes of compute by the authors' own estimate). That is consistent only with fast automated work. The README correctly says the timestamps are self-asserted.
- **Was the rank p's failure real?** Yes, partly. On my 300 shared synthetic draws the rank p gives any-BH = 0.093 (> 0.08) and Seven Sleepers G FPR = 0.103. Both reproduce the authors' rank-null failure (0.135 and 0.115 at n = 200).
- **Does the Gaussian p fix it?** Only for the family-wise BH criterion (0.050). For Seven Sleepers G, the Gaussian p is no better (0.113). The stated mechanism in DEVIATIONS (few independent values in a smooth curve) affects the Gaussian p too: a standard deviation estimated from an autocorrelated curve with roughly 7–20 effective degrees of freedom is biased low, which gives t-like tails. The Seven Sleepers curve, built on 49-day outcomes, is the smoothest, which is why it fails under both methods.
- **Honesty.** D1 is documented, gives a reason, keeps the rank p as a secondary result, and (as checked) does not change any verdict. It is honest in intent. It overstates the result of the re-check ("PASS"), and it does not flag that the acceptance band was not adjusted when n went from 200 to 1000. For n = 1000 an equivalent binomial band is about [0.037, 0.064]. Seven Sleepers G (0.090), St Swithin G (0.020), Medardus G (0.035) and others would fall outside it.
- **Frozen-rank verdicts.**
  - Rank p values: Buchan G 0.006, Altweibersommer J 0.042, all others ≥ 0.27.
  - BH: q(Buchan) = 0.090, q(Altweibersommer J) = 0.31.
  - Holm: 0.090.
  - Result: same verdicts (all NOT SUPPORTED); twist NOT SUPPORTED. **Confirmed.**

### (b) Independent re-implementation

I wrote all parsing, anomaly, contrast, persistence, rain and Buchan code from FREEZE.txt (`_referee_audit/scripts/reimpl.py`).

| Test | Mine: Z / effect / hit / p_rank / p_gauss | Bundle |
|---|---|---|
| Ice Saints G (pooled) | −0.1789 / −0.0153 °C / 0.491 / 0.5791 / 0.5823 | −0.1789 / −0.0153 / 0.491 / 0.5791 / 0.5827 |
| Ice Saints G, HadCET only | Z −0.623, −0.082 °C, n = 254 | secondary: −0.0817 °C, n = 254 |
| Ice Saints G, Klementinum | Z 0.230, +0.043 °C, n = 249 | +0.0430, n = 249 |
| Christmas thaw G (pooled) | 0.3568 / +0.091 °C / 0.522 / 0.3403 / 0.3367 | 0.3568 / 0.0910 / 0.522 / 0.3403 / 0.3366 |
| Christmas thaw J | −1.1502 / −0.216 °C / 0.484 / 0.9194 / 0.9256 | identical |
| Seven Sleepers G | 4.5236, r 0.2757, hit 0.581, 0.4716 / 0.4843 | identical (0.4844) |
| Seven Sleepers J | 5.3175, r 0.3190, hit 0.616, 0.3194 / 0.2431 | identical |
| Seven Sleepers J, HadCET r | 0.378 (n = 254) | C1: 0.3775 (n = 254) |
| St Swithin G, EWP only | t 1.34, +1.64 wet days, n = 95 | per-series file consistent |
| St Swithin G (pooled) | 1.0044 / +0.830 / 0.507 / 0.5433 / 0.5392 | identical (0.5394) |
| Buchan G | 0.4596 / hit 0.505 / 0.0060 / 0.0274 | 0.4596 / 0.505 / 0.0060 / 0.0278 |
| Buchan J (+11) | −0.116 / 0.6896 / 0.6689 | −0.117 / 0.6896 / 0.6703 |

The only discrepancy is at 8 start dates (doy 6–9 and 351–354). There a flank partly leaves the record in the first or last year. `window_mean` in `lore.py` then drops that whole flank, whereas the FREEZE "≥ 80% of flank days" rule would keep the year. Z changes by at most 0.09 at those dates, null ranks move by at most one place, and the Gaussian p changes in the fourth decimal. This is a trivial implementation deviation and is not verdict-relevant, but it should be noted. The literal St Swithin numbers (50 wet 15 Julys in EWP; 0 cases of ≥ 36 wet days; maximum 33; mean 21.7) and the persistence ranks (121 dates with a higher r) were also reproduced.

### (c) Soundness of the test

- **Is the null fair for "is this date special"?** Comparing the date with dates 16–182 days away directly answers "is this date more saying-like than other dates", and it automatically absorbs the positive Z that every date shows for persistence and rain. It is conservative for the different question "is there any real cold or warm spell here". The real Z curves have more date-to-date spread than the AR(1) synthetic data: null sd 0.77–0.90 for the Type-A curves against 0.58 synthetic, and 1.26 against 0.52 for Seven Sleepers. Real calendar structure elsewhere in the year therefore raises the bar. However, the one-sample reading of the same statistics is also null (see §1), so the choice of null does not drive the conclusion.
- **Seven Sleepers, whole-year null.** The curve is strongly seasonal (Z about 6–7 in winter, about 3 in spring; see the figure). A Gaussian standard deviation from a curve that is part seasonal cycle and part noise is not a good null model. The same-season null (secondary) gives p = 0.38 (G) and 0.11 (J). The conclusion that the date is not special holds under both. The lag-scan argmax is at +20 days, the edge of the scan window, so persistence keeps rising into July rather than peaking at 7 July.
- **3-harmonic climatology and flanks.** Because the contrast is window minus flanks of anomalies, slow seasonal curvature cancels. The residual from the harmonic fit on 5–20-day scales *is* the singularity signal being tested, so the fit does not bias it. I see no material bias.
- **Pooling 4 correlated series.** The calendar null is computed on the pooled curve, so inter-station correlation is handled. But pooling London, Prague, Stockholm and Milan dilutes regional sayings: Ice Saints and Schafskälte are Central European/Alpine, and St Swithin is English. The per-series numbers (in `secondary.json` and `primary.json` `per_series`) are also null at the home stations (for example, Klementinum Schafskälte G: Z = −0.73, the warm side). The README should state this explicitly rather than leave it to the JSON.
- **Year inclusion.** The rule is sensible. The edge-of-record deviation is noted in (b).
- **Power (C3).** See (e). At realistic lore effect sizes (singularity amplitudes in the classical literature of order 1 °C), the test would flag the feature as at least REAL BUT WEAK. The HOLDS bar (hit ≥ 0.60) needs about 0.75 °C in every year. The verdict labels therefore mix detectability with a practical-reliability bar, and the README should explain that.

### (d) Julian shift and the twist test

- **The shifts.** +10 is the Julian–Gregorian gap from 1582 to 1700 (Catholic Central Europe, 1582–84). +11 is the gap from 1700 to 1800 (Britain, 1752). Both are correct *at adoption*. But the gap depends on when a saying became fixed: about 7 days around 1200, 8 around 1300, 9 around 1400, 10 from 1500. MeteoSwiss itself puts the Ice Saints at 19–23 May (+8). The St Swithin rhyme is attested by around 1600, when the gap was 10. The secondary sweep (+8…+13) covers this partly, and all of it is null. The README should say the shift assumes the saying was fixed in the 16th–18th centuries.
- **Set membership.** Ice Saints, Siebenschläfer, St Swithin and Medardus are genuine feast-day sayings. Weihnachtstauwetter is a statistically identified 20th-century singularity, analogous to Buchan, and arguably belongs with the negative controls rather than in the twist test. Excluding Schafskälte and Altweibersommer was correct.
- **Sign-flip test.** D = (+0.051, −1.507, +0.794, −0.252, +0.974); mean 0.0118; p = 15/32 = 0.469. **Reproduced.** The minimum attainable p is 1/32, and any single negative D gives p ≥ 2/32 > 0.05. The test therefore requires unanimity, and with 2 of 5 D negative it could not succeed. D also mixes scales (Z contrasts, Fisher-z, Welch t), and St Swithin and Medardus share one pooled rain curve. "NOT SUPPORTED" is correct, but the README should state the power limit. Without the Christmas thaw, p = 3/16 = 0.19.

### (e) Controls

- **C1.** Reproduced: J r = 0.213–0.393, hit 0.59–0.67, Stouffer p = 2.5e−13. The README's "≈ 3e−13" is right. Note that the permutation p values are floored at 1/10001, so the Stouffer p is a floor. Correctly computed and reported.
- **C2a.** Naive rate 0.92–0.98, as reported. Two implementation details differ from the FREEZE text: it is computed *per station* rather than "in the pooled climatology", and the most extreme contrast is chosen by |mean| (two-sided). This is minor, but the wording should match.
- **C2b.** See (a). On the same draws, the Gaussian p FPR at 0.05 ranges from 0.020 to 0.113, with Seven Sleepers G 0.113 and Ice Saints J 0.083. The rate at the 0.01 level is 0.03 for Seven Sleepers G under both methods, three times nominal. The rain tests are conservative (0.013–0.037).
- **README C2 sentence.** "The frozen test gave false positives at 2–9% per saying" is wrong as worded; it is the amended test.
- **C3.** Correct as computed (power 1.0) but trivial: in the synthetic data −0.5 °C gives Z ≫ 3. It is not computed at the verdict level (see §1, point 2).
- **Adequacy of the synthetic model.** AR(1) with a single lag-1 coefficient and seasonal standard deviation lacks:
  - the low-frequency, weeks-long persistence that real series show (real Seven Sleepers r ≈ 0.27–0.32, against much smaller values implied by AR(1) with φ ≈ 0.8);
  - seasonally varying persistence;
  - skewness.

  The two-state Markov rain model (amounts fixed at 2 mm) lacks multi-week wet-spell clustering. The consequence is that real Z curves are smoother and more structured than the synthetic ones, so the real-data Gaussian and rank p values are probably *more* anti-conservative than C2 indicates. This biases toward false *positives* for the sayings. The negative conclusions are therefore safe, and any marginal positive (Buchan pre-1900, Altweibersommer J p = 0.045) should be discounted further.

### (f) Data handling

- **ECA&D flags.** Only Q=0 is used. Klementinum TG has 93 Q=9 and 6 Q=1 values. **Milan TG is Q=9 from 2018**, so the series effectively ends in 2017 (D3, correct). Milan RR ends 2008-12.
- **Splicing:**
  - **Milan TG:** Brera/Maugeri (source 105249) to 2008, then ARPA Milano V. Marche (178864), with fills from V. Feltre and Cinisello, 2009–2017. That is a change of urban site that is not mentioned anywhere.
  - **Stockholm TG:** Moberg's homogenised series (source 100030) for 1756–1858, then SMHI (136122) from 1859, then Stockholm_A from 2024.
  - **Stockholm RR:** from 1859 only. The wet-day frequency (≥ 1 mm) rises from 0.237 (1859–1899) to about 0.28 after 1900, a likely inhomogeneity.
  - **Uppsala:** TG 1840–1985 plus an AWS from 1985; RR is one source.
  - **Klementinum RR:** a gap from May 2005 to July 2010, then Klementinum2. Not mentioned in the README.

  Level shifts cancel in window-minus-flank contrasts and are partly removed by the 31-year detrending. Wet-day frequency shifts mainly affect the rain base rates, not the date contrast. The impact is minor, but it should be documented.
- **Units.** ECA&D 0.1 °C and 0.1 mm are correctly scaled. HadCET and HadEWP are in °C and mm, with no missing codes in the 1772–2025 HadCET range.
- **Leap days.** Dropped by month-day mapping, which is fine.
- **Calendars.** All series are Gregorian over the periods used (Prague since 1584, Milan 1582, Stockholm data from 1756 after Sweden's 1753 switch, HadCET from 1772). The Uppsala 1753 rule is moot (D2, correct).
- **Early series.** Daily values in the 18th and early 19th centuries come from 2–3 fixed-hour readings, and pre-1878 daily CET is constructed by scaling single-station data to monthly CET. This is acceptable for contrasts but should be mentioned.
- **End year.** 2025 is complete. The raw Met Office files run to 2026-12-11, and the analysis cuts correctly at 2025.
- **Provenance.** `data/fetch.log` contains only "done". There are no checksums, file dates or ECA&D release identifier (the files say "created 11-11-2026"). Because HadEWP "values may change after QC", exact reproducibility is not guaranteed.

### (g) Prior art

PRIOR_ART.md is a scout card ("to be extended before release") that was never extended, and it gives no URLs for the DWD or Met Office claims. What exists:
- **Ice Saints:** MeteoSwiss (no frost excess; discusses the Gregorian shift to 19–23 May) and meteoblue (Basel, null).
- **St Swithin:** the Met Office (no 40-day sequence since records began).
- **Siebenschläfer:** DWD material (hit rates of roughly 55–80% depending on region and period; the relevant window is 27 Jun–~8 Jul, often explained by the Julian date).
- **Buchan:** McIntosh (1953, QJRMS 79), tested on about 150 years of Edinburgh temperature, found recurrences on Buchan dates not significantly different from chance. There is also an informal CET test (weatherdiary.uk).
- **Singularities:** Schmauß (1920s), Baur, Flohn & Hess (Großwetter-Singularitäten), Lamb (1950, QJRMS), and Godfrey, Wilks & Schultz (2002, BAMS) as cited.
- **Proverb verification:** Matczak et al. (2020, *Weather, Climate and Society* 12, 405–419), 28 Polish proverbs, which also found a decline in accuracy over time.
- **Dines 1902:** cited vaguely. Wikipedia credits Dines with calling the Ice Saints a selective-reporting myth. It needs a proper reference.

I found no study that formally pre-registers and tests the Julian-shift prediction across several sayings. The novelty claim ("eight sayings tested together on the longest daily series, with the Julian shift written down as a prediction before looking") is fair if worded as a *pre-registered test*. It must acknowledge that the Julian-date idea is long discussed (MeteoSwiss, DWD, popular literature) and that Buchan's spells were tested before (McIntosh 1953).

### (h) README against the results files (line by line)

- **Table:** every number matches `primary.csv` after rounding (checked all 16 rows, including q = 0.34 for Altweibersommer J and Buchan G, and Buchan J p = 0.67).
- **"Answer" paragraph:** correct; sign-flip p = 0.47.
- **Ice Saints bullet:**
  - "averages 0.02 °C warmer": the signed effect is −0.015 °C, so this is correct.
  - "49%": correct.
  - "0.10 °C colder to 0.12 °C warmer": correct (Stockholm +0.100 colder, Milan 0.122 warmer).
  - "about 250 years each": correct (249–270).
- **St Swithin bullet:**
  - 95 years, 50 wet, 0 cases of ≥ 36, maximum 33, average 22: correct.
  - "four continental series never": correct (Klementinum, Stockholm, Milan, Uppsala, maximum 12–22).
  - Caveat: the literal count treats missing days as dry. This is negligible.
- **Seven Sleepers bullet:**
  - 62% and 59%: correct.
  - **"121 start dates do better than 7 July": misleading.** 121 dates have a higher *r*. Only 62 have a higher *hit rate*, and 105 of the 121 lie outside ±15 days. Reword it.
- **Data section:** spans are correct. Missing: Milan TG site splice 2009–2017, the Klementinum RR gap 2005–2010, Q=9 for Milan TG from 2018, and the Stockholm source change.
- **"FREEZE.txt was committed before any data file was opened":** FREEZE itself says the ECA&D station metadata were read. Say "before any outcome data were opened".
- **C2 paragraph:** "The frozen test gave false positives at 2–9%" is wrong (it is the amended test). "PASS after one fix" is overstated (see (a) and (e)). Report Seven Sleepers G at about 0.09–0.11 under both p methods.
- **C3 paragraph and "What this is and isn't":** "we would see a 0.5 °C spell" is correct only for detection. Such a spell would be classed REAL BUT WEAK, and HOLDS needs about 0.75 °C in every year.
- **Secondary: "Buchan's spells pass in the pre-1900 data alone (q = 0.017, hit 51%)":**
  - The numbers reproduce (my pre-1900 Gaussian p = 0.0011, rank p = 0.003, all 9 spells positive but each weak).
  - "Pass" overstates it: the split was not frozen, there are about 13 secondary analyses with no adjustment, the Gaussian p is anti-conservative, and the verdict is REAL BUT WEAK, not HOLDS.
  - The sentence "That fits a pattern found in one era that did not last" is an interpretation that FREEZE §10 asked to avoid. Possible confounders include partial temporal overlap with Buchan's 1857–1866 source data and early-record inhomogeneities.
  - Rewrite as "reaches q = 0.017 in an unplanned pre-1900 split (REAL BUT WEAK; hit 51%); not significant after 1900; descriptive only."
- **"No saying holds in any of them":** true (Buchan pre-1900 is REAL BUT WEAK, not HOLDS).
- **Missing from the README:**
  - the rank p for Buchan G (0.006, q = 0.09);
  - the twist test's need for unanimity (minimum p = 1/32);
  - the scoring of the written expectations (E2 failed; the rest matched).
- **Figure:** consistent with `primary.json`. The caption "sit inside the grey band" is correct (Buchan G at 0.46 against a band edge of about 0.47 is borderline; say so).

### (i) Release hygiene and licences

- **Paths and secrets.** There are no local paths, secrets or e-mail addresses in tracked files. The commit author uses a GitHub noreply address.
- **Git history.** `README.md.cuts`, added in `a70d1ec` and deleted in `d8e8f3e`, remains in history. It holds internal drafting notes that quote the author's other repositories and refer to the author in the third person. Rewrite or squash the history before publishing. The `.gitignore` entries `CLEAN_ROOM_R*/` and `referee_r*` expose workflow internals; this is harmless but can be removed.
- **Licence files.** There is no LICENSE file for the stated "Code MIT, text and figures CC-BY-4.0". Add LICENSE files.
- **HadCET/HadEWP.** Add the OGL v3.0 attribution ("Contains public sector information licensed under the Open Government Licence v3.0") and the dataset citations: Parker et al. 1992 for HadCET, and Alexander & Jones 2001 as the file itself requests for HadEWP.
- **ECA&D.** The raw data are not redistributed (correct). The station-list files committed in `data/meta/` carry ECA&D's "use freely with acknowledgement" header, which is acceptable. The data files carry "non-commercial research and education" terms. The README should state these terms and that CC-BY applies only to the authors' own text and figures. Klein Tank et al. 2002 is cited (good).
- **Pinned versions.** `requirements.txt` pins exact versions, but there is no record of the Python version.

---

## 3. Required fixes

| # | Fix | Severity |
|---|---|---|
| 1 | Re-state C2b honestly. On shared draws the D1 Gaussian p does not fix Seven Sleepers G (about 0.09–0.11 FPR under both methods). Either calibrate p values against the synthetic null distribution (or use a t-tail with effective degrees of freedom), or report C2b as "PASS for family-wise BH, FAIL for B1 G (anti-conservative)". Flag in DEVIATIONS that n was raised to 1000 without tightening the n = 200 band. | NON-FATAL |
| 2 | Fix the README C2 sentence: "frozen test" → "amended test (D1)". Report the rank-p Buchan G result (p = 0.006, q = 0.09) in the table or text. | NON-FATAL |
| 3 | Report power at the verdict level: the minimum effect giving q < 0.05 (about 0.4–0.5 °C in every year) and giving HOLDS (about 0.75 °C in every year, or about 1.5 °C in half the years). Add the 95% CI of the pooled Ice Saints contrast (about −0.015 ± 0.2 °C). Reword "we would see a 0.5 °C spell". | NON-FATAL |
| 4 | Reword the pre-1900 Buchan paragraph: unplanned split, multiplicity, REAL BUT WEAK not "pass", no causal or interpretive claim, possible overlap with Buchan's source years. | NON-FATAL |
| 5 | Fix the Seven Sleepers "121 start dates do better" line (it counts r, not hit rate; 62 dates by hit rate; 105 outside ±15 days). | NON-FATAL |
| 6 | Describe the twist test's power limit (needs all 5 D > 0; minimum p = 1/32). Justify or drop the Christmas thaw as a "feast-anchored" saying (its p would be 3/16 without it). State that the +10/+11 shift assumes the sayings were fixed in the 16th–18th centuries (earlier origins imply +7…+9). | NON-FATAL |
| 7 | Complete PRIOR_ART.md: McIntosh 1953, Lamb 1950, Flohn & Hess / Schmauß / Baur, Matczak et al. 2020, proper Dines reference, URLs for the DWD and Met Office statements, MeteoSwiss's shift discussion. Narrow the novelty claim accordingly. | NON-FATAL |
| 8 | Document the data caveats in the README: Milan TG site splice 2009–2017 and Q=9 from 2018; Klementinum RR gap 2005–2010; Stockholm source changes and wet-day-frequency shift; early fixed-hour daily means; pre-1878 CET construction. Record checksums and download dates for the raw files. | NON-FATAL |
| 9 | Note or fix the edge-of-record flank deviation in `lore.window_mean` (whole flank dropped instead of applying the 80% rule; 8 dates; not verdict-relevant). Align the C2a wording with its per-station, two-sided implementation. | NON-FATAL |
| 10 | Release hygiene: remove `README.md.cuts` from history; add LICENSE files; add the OGL attribution and the HadCET/HadEWP citations; state the ECA&D terms of use; tidy `.gitignore`. | NON-FATAL |
| 11 | Mention per-station (home-series) results in the README for the regional sayings (Ice Saints and Schafskälte at Klementinum; St Swithin at EWP), since pooling dilutes regional sayings. | NON-FATAL |

No FATAL issues. The main claim (no saying's date stands out and no Julian-shift signal, with the reported effect sizes) was reproduced independently and is robust to the choice of p method and null. Every identified bias favours the sayings, so it strengthens rather than threatens the null.

VERDICT: ACCEPT_WITH_EDITS
