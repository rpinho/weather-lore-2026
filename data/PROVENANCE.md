# Raw data provenance

Downloaded 2026-12-12 (US Eastern) with `src/fetch_data.sh`. The analysis uses complete years up to 2025 only.
The Met Office files are updated daily ("values may change after QC"), so a later download can differ slightly.
ECA&D blended files: "file created on: 11-11-2026". Python 3.14, packages pinned in requirements.txt.

SHA-256:
```
07b03ae980308846287dd7aadf549f022af483e6c9b2a0f55043d2f9d2c22f54  HadCET_meantemp_daily_totals.txt
7faf79ce8dec989c32a00d08e78815473e6fef3ac403c8339ea1ebee6472b34e  HadEWP_daily_totals.txt
24f989c024520cdf82728709065c91572212b60080f0bdcffe347d1ccccdf1a2  ECA_blend_tg.zip
2f8366c1a4969dd7d4b61b6b8744395fe504bf9b06c4b05940d5ef0277c25a1e  ECA_blend_rr.zip
74c74af7990026e392aee7f3df957a441de0a53cc627954dddbc4a8d402d9af0  eca_tg/TG_STAID000027.txt
7b0e263bc30217241a5edfb688cf16f5213a3d2ba666ea55b9905bd6783d9397  eca_tg/TG_STAID000010.txt
b6baae5f07e0949be419e037fd2118e4c035f4a65fff230d321cccf5cbb639f7  eca_tg/TG_STAID000173.txt
9f69ff0bc7ad0dc606e89e61413e23f4314e45b912caf044b7a62d64e1d6a0d5  eca_tg/TG_STAID000426.txt
8cc056dd50bb0b73dfa17238c827ff46a3e0490aa01478ef665569e84181f918  eca_rr/RR_STAID000027.txt
f11f2a83ee2fd1cb0503b3630fec19a7a6663d6c237f12382c59352bcacc3d6e  eca_rr/RR_STAID000010.txt
bfee60af5b208f6b7baabc1d09ade24e97d62ba1dcaea420452b00c06e8ef2e2  eca_rr/RR_STAID000173.txt
244da3481cb00cd02b516dcd7e8b5584cbb7a69fe815cdcc5b215aae7542994b  eca_rr/RR_STAID000426.txt
```

Known splices and gaps in the ECA&D blended series (from `sources.txt`, found by the referee):
- Milan TG: Brera (Maugeri) 1763–2008, then ARPA Milano V. Marche with fills from V. Feltre and Cinisello 2009–2017; quality flag 9 from 2018, so the series ends in 2017. Milan RR ends 2008-12.
- Stockholm TG: Moberg's homogenised series 1756–1858, SMHI from 1859, Stockholm_A from 2024. Stockholm RR starts 1859; its wet-day frequency rises from 0.24 (1859–1899) to about 0.28 after 1900.
- Prague-Klementinum RR: gap May 2005–July 2010, then Klementinum2.
- Uppsala TG: 1840–1985, then the automatic station. Uppsala RR is one source from 1836.
- Early daily means come from 2–3 fixed-hour readings; pre-1878 daily CET is single-station data scaled to monthly CET (Parker et al. 1992).
Level shifts cancel in the window-minus-flanks contrasts and are partly removed by the 31-year detrending.
