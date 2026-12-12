#!/bin/sh
# Downloads the public raw data into data/raw (no login). ~2.8 GB for the two ECA&D zips.
set -e
cd "$(dirname "$0")/../data/raw" 2>/dev/null || { mkdir -p "$(dirname "$0")/../data/raw"; cd "$(dirname "$0")/../data/raw"; }
curl -sS -o HadCET_meantemp_daily_totals.txt https://www.metoffice.gov.uk/hadobs/hadcet/data/meantemp_daily_totals.txt
curl -sS -o HadEWP_daily_totals.txt https://www.metoffice.gov.uk/hadobs/hadukp/data/daily/HadEWP_daily_totals.txt
for v in tg rr; do
  curl -sS -o ECA_blend_$v.zip https://knmi-ecad-assets-prd.s3.amazonaws.com/download/ECA_blend_$v.zip
  V=$(echo $v | tr a-z A-Z)
  unzip -o -q -j ECA_blend_$v.zip ${V}_STAID000027.txt ${V}_STAID000010.txt ${V}_STAID000173.txt ${V}_STAID000426.txt sources.txt -d eca_$v
done
# Met Office files are updated daily; the analysis uses complete years up to 2025 only.
