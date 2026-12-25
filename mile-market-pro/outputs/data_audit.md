# Data audit

- Event editions in source registry: 12
- Event editions with results: 12
- Race fields with results: 24
- Performance rows: 389
- Runner IDs after name normalization and verified alias matching: 228
- Runner IDs with 2+ results: 90
- Runner IDs with 3+ results: 43
- Records with a full birth date: 274
- Records with birth year only: 10
- Records without a birth date: 105
- Records with a country code: 302
- Field count and consecutive place checks: passed

## Field sizes

| Event | Sex | Finishers | Expected |
|---|---:|---:|---:|
| BAA_2024 | F | 10 | 10 |
| BAA_2024 | M | 12 | 12 |
| BAA_2025 | F | 11 | 11 |
| BAA_2025 | M | 11 | 11 |
| BAA_2026 | F | 12 | 12 |
| BAA_2026 | M | 13 | 13 |
| FIFTH_2024 | F | 20 | 20 |
| FIFTH_2024 | M | 19 | 19 |
| FIFTH_2025 | F | 26 | 26 |
| FIFTH_2025 | M | 24 | 24 |
| FIFTH_2026 | F | 23 | 23 |
| FIFTH_2026 | M | 27 | 27 |
| GUARDIAN_2024 | F | 13 | 13 |
| GUARDIAN_2024 | M | 16 | 16 |
| GUARDIAN_2025 | F | 9 | 9 |
| GUARDIAN_2025 | M | 13 | 13 |
| GUARDIAN_2026 | F | 14 | 14 |
| GUARDIAN_2026 | M | 17 | 17 |
| USATF_2024 | F | 14 | 14 |
| USATF_2024 | M | 15 | 15 |
| USATF_2025 | F | 15 | 15 |
| USATF_2025 | M | 20 | 20 |
| USATF_2026 | F | 17 | 17 |
| USATF_2026 | M | 18 | 18 |

Expected field sizes were recorded from the official final result tables. The analysis stops if a field's count or placing sequence does not match the registry.

Runner IDs use normalized names, with a small number of name variations merged only when the official birth date and country agree. This is not a universal official athlete-ID system, so unresolved spelling variations may still split one runner into more than one ID.
