# Data sources and scope

## High school

- **Source:** Athletic.net, manually collected by Jonah Mathew.
- **Season:** 2026 outdoor track
- **Events:** boys' and girls' 1 Mile results. These are not considered as 1600m results.
- **Sample:** 166 performances across six Massachusetts meets, 89 boys and 77 girls results.
- The original dataset is kept locally and is not shared publicly because it contains records for high-school athletes. 
- Aggregate summaries calculated from the actual data set are included in `outputs/public/`. The public summary tables hide the fastest and slowest individual high-school times in each group.

## Collegiate

- Sample: NCAA Division I Indoor Track & Field Championships, men's and women's mile finals, on March 14, 2026.
- Venue: Arkansas-Randal Tyson Track Center, Fayetteville, Arkansas, indoor track.
- **Source:** Flash Results' official NCAA championship timing and results pages.
- Men's results: https://flashresults.ncaa.com/Indoor/2026/005-2-01.htm
- Women's results: https://flashresults.ncaa.com/Indoor/2026/021-2-01.htm
- Sample size: 10 men and 10 women, the top ten finishers in each final.
- This is a championship sample, so due to a lack of random sampling it is not representative of the entire population of collegiate/D1 track athletes.

## Elite/open road-mile sample

- Sample: New Balance 5th Avenue Mile, September 13, 2026, men's and women's road-mile finals.
- Source: World Athletics official competition results: https://worldathletics.org/competition/calendar-results/results/7242471
- Sample size: 27 men and 23 women.
- The CSV keeps the time text as shown by the source, including the trailing `h` qualifier. The numeric seconds field is parsed from the numeric part, and the qualifier is not reinterpreted.
- This road-mile sample is kept separate from track-mile results.

## How results are selected and used

- Only completed results shown in the cited final result tables are included in the collegiate and elite/open samples. DNS/DNF marks are not included.
- Relative z-scores are calculated within sex-specific event fields, not across all competition levels together.
- The athlete-level Bayesian model uses only the high-school data. NCAA and elite/open results are comparison samples, not training data for the model.
- Raw times are not directly compared across outdoor high-school track, indoor collegiate track, and elite road races without a separate adjustment model.

## Source limitations

The high-school result spreadsheet does not save individual Athletic.net result URLs or a result-status field. Some school names are cut off in the spreadsheet. These names are kept as they appear and the truncation doesn't really affect anything. The current analysis does not use school names, so these cut off names do not affect its results.
