# Data sources and scope

## High school

- Source: Athletic.net, manually collected by the project author.
- Season: 2026 outdoor.
- Events: boys' and girls' 1 Mile.
- Sample: 166 performances across six Massachusetts meet contexts, 89 boys and 77 girls.
- The original workbook is held locally by the researcher at `data/private/high_school_2026.xlsx` and is not part of the public repository because it contains identifiable school-age athlete records.
- The first workbook sheet is mapped to boys/men and the second to girls/women. The source workbook did not retain individual result URLs or result-status fields, so row-level provenance cannot be reconstructed from the workbook alone. Six records have truncated school labels; all six are single-observation entries and none is part of the repeated-athlete histories used in the Bayesian model.
- Aggregate summaries calculated from the actual workbook are included in `outputs/public/`. Public summary tables withhold the fastest and slowest high-school times within each group.

## Collegiate

- Sample: NCAA Division I Indoor Track & Field Championships, men's and women's mile finals, March 14, 2026.
- Venue: Arkansas-Randal Tyson Track Center, Fayetteville, Arkansas, indoor track.
- Source: Flash Results' official NCAA championship timing/results pages.
- Men's results: https://flashresults.ncaa.com/Indoor/2026/005-2-01.htm
- Women's results: https://flashresults.ncaa.com/Indoor/2026/021-2-01.htm
- Sample size: 10 men and 10 women, the top ten finishers in each final.
- The supplied CSV preserves names, teams, class years, places, and finishing times as displayed in the public results. This championship-final sample is not representative of all collegiate runners.

## Elite/open road-mile sample

- Sample: New Balance 5th Avenue Mile, September 13, 2026, men's and women's road-mile finals.
- Source: World Athletics official competition results: https://worldathletics.org/competition/calendar-results/results/7242471
- Sample size: 27 men and 23 women.
- The supplied CSV preserves the source's displayed time text, including the trailing `h` qualifier. The numeric seconds field is parsed from the numeric portion; the qualifier is not reinterpreted.
- This road-mile sample is kept separate from track-mile results.

## Inclusion and modeling rules

- Only completed results shown in the cited final result tables are included in the collegiate and elite/open samples. DNS/DNF marks are not included.
- Relative z-scores are calculated inside sex-specific event contexts, not across all levels combined.
- The athlete-level Bayesian shrinkage model is fitted to the high-school data only. Collegiate and elite/open data are comparison samples, not model-training data.
- Raw times are not directly compared across outdoor high-school track, indoor collegiate track, and elite road races without a separate adjustment model.

## Provenance limitations

The high-school workbook did not preserve individual Athletic.net result URLs or a result-status field. Some school labels are visibly truncated in the workbook. Those labels are retained as supplied and are not guessed or expanded. The high-school aggregate findings do not require using those labels for school-level analysis.
