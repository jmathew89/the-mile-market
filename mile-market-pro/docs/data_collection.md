# Data collection rules

## Included results

Use the official World Athletics result page listed in `data/raw/events.csv` and collect the final men's and women's road-mile fields. For the Fifth Avenue Mile, use the specifically designated Elite Event E field where the page separates it from the open race. For the Guardian Mile, use Elite Event F when the page labels it separately. For the B.A.A. and USATF events, use the official men's and women's mile-road championship/invitational finals.

Include athletes with an official finishing place and time. Exclude DNS, DNF, disqualified, non-finish, non-mile, non-road, and open/mass-participation fields. Do not mix in indoor or outdoor track miles.

## Required fields

- `event_id`: key from `events.csv`.
- `sex`: `M` or `F`, based on the official event category.
- `place`: official finishing place.
- `athlete_name`: name as shown by the source.
- `athlete_id`: stable ID used to link the same runner across events.
- `birth_date`: source date of birth when available; leave blank if unavailable.
- `country`: source country code when available; leave blank if unavailable.
- `mark_text`: official time text, preserved exactly, including any suffix.
- `time_seconds`: numeric time in seconds for calculations.
- `identity_match_method`: how the record was linked, such as `exact_normalized_name`, `dob_country_verified_alias`, or `manual_alias_verified`.

## Athlete matching

Do not merge athletes based only on a similar name. Prefer matching by sex, date of birth, and country. When a birth date is missing, use an exact normalized name as the provisional match key. Review likely aliases against official athlete profiles or other official results. Do not merge runners based only on a similar-looking name. Keep unresolved records separate rather than guessing.

## Quality checks

For every race field:

- Check that place numbers are unique and consecutive where the official table indicates a complete field.
- Check that each athlete appears at most once in the same sex-specific event.
- Check that numeric times parse and are positive.
- Preserve the original time string so parsing can be audited.
- Record any gaps, disqualifications, or source-page differences in the research log.

The source pages can be updated after the race. Record the collection date in the research log when the transcription is made.

## Current source inventory

The current registry contains twelve event editions across 2024, 2025, and 2026. The expected men's and women's finisher counts are recorded in `data/raw/events.csv`. The loader checks that each field matches those counts and that finishing places run consecutively from first through last.

Athlete IDs are built from normalized names. The current data include one verified surname variation merged using the same official birth date and country. This is still a limited matching method. Similar-looking names are not merged unless there is clear supporting information.
