# Deviations from FREEZE.txt (fcd045a)

All of these were made before any primary (saying-date) result was computed on real data.
At that point only control C1 had been run on real data; it uses the persistence-exists test, not the calendar-shift null.

## D1 — calendar-shift p: Gaussian standardisation instead of rank (2026-12-12, found by control C2)
- **What failed:** with the frozen rank p (FREEZE §4), C2b FAILED on 200 synthetic sets (results/controls_rank_null_200.json).
  Siebenschläfer G false-positive rate was 0.115 (> 0.09). Any-BH discovery share was 0.135 (> 0.08).
- **Why:** Z(d) is smooth across neighbouring dates (windows plus 10-day flanks), so the 334 null dates hold only ~15–20
  independent values. The rank p can reach 1/335 even though the target only has to beat ~20 independent draws, so the
  extreme tail is anti-conservative and BH over-discovers.
- **Fix:** p = upper normal tail of (Z(d) − mean(Z_null)) / sd(Z_null), with the same null set of dates
  (16 ≤ |d′−d| ≤ 182). Same question (is the date special compared with the rest of the calendar?), but the tail comes
  from the spread of the curve instead of its rank. The rank p is still computed and reported as a secondary.
- **Re-check:** C2 rerun with 1000 synthetic sets (results/controls.json): every false-positive rate is within
  [0.020, 0.090]; any-BH share 0.055; the p < 0.005 rate is 0.001–0.013 per definition. PASS.
  Siebenschläfer G sits at the upper edge (0.090), so B1 results get one extra line of caution in the report.
- **n raised from 200 to 1000** so the binomial band is not driven by noise. With 16 definitions and n = 200, the
  low edge of 0.02 is crossed by chance about a third of the time. Low-side crossings are conservative in any case.

## D2 — Uppsala span (data, not a method change)
ECA&D's blended Uppsala series (STAID 426) starts in 1840 (TG) and 1836 (RR), not 1722. The 1753 calendar cut-off
therefore never applies. Uppsala is secondary only.

## D3 — Milan span (data)
The ECA&D blended Milan series (STAID 173) ends in 2017 for TG and 2008 for RR. Used as is.

## D4 — honest restatement of C2b after the blind referee (2026-12-12, after primary results)
The referee ran rank and Gaussian p on the same 300 synthetic draws. The Gaussian p (D1) fixes the family-wise
criterion (any-BH share 0.050, against 0.093 for the rank p). It does **not** fix Seven Sleepers G: its false-positive
rate is about 0.09–0.11 under both methods (0.113 on the referee's draws, 0.090 on ours), and about 0.03 at the 0.01
level. Raising n from 200 to 1000 while keeping the n = 200 band was a second loosening that should have been flagged:
for n = 1000 an equivalent band is about [0.037, 0.064], and several definitions fall outside it (mostly on the
conservative side: the rain tests). The correct summary is: **C2b PASS for the family-wise BH criterion; Seven
Sleepers G mildly anti-conservative (~2× nominal).** The AR(1) model also lacks real weeks-long persistence, so real
p values are probably somewhat anti-conservative too. Both biases favour the sayings, so the null verdicts stand.
No result was changed.

## D5 — implementation notes found by the referee (no verdict effect)
- At 8 start dates (doy 6–9 and 351–354), in the first or last year of a series, `lore.window_mean` drops a flank that
  partly leaves the record instead of applying the 80% rule. Z moves by at most 0.09 at those dates; no target date is
  affected.
- C2a is computed per station, with the most extreme contrast chosen two-sided (by |mean|), not "in the pooled
  climatology" as FREEZE §7 says.
- The written expectations (FREEZE §9): E1, E3–E9 matched; E2 (Schafskälte HOLDS or REAL BUT WEAK) was wrong.
