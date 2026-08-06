# Suginami Rails import verification

- Verification date: 2026-08-05
- Source run: `2026-07-30_184916_tokyo_suginami_weekly`
- Batch run: `2026-07-30_184916_tokyo_suginami_weekly_verification_sample`
- Source observation time: `2026-07-30T18:49:16+09:00`
- Scope: JMPSA `area13`, 杉並区, temporary parking
- Search complete: `false`

## Result

The clean first import passed with no discrepancies.

| Measure | Expected | Committed |
| --- | ---: | ---: |
| Parking spots | 10 | 10 |
| Parking rates | 35 | 35 |

Importer result:

```json
{
  "processed": 10,
  "created": 10,
  "updated": 0,
  "observed": 0,
  "unchanged": 0,
  "reactivated": 0,
  "rates_replaced": 0
}
```

## Mechanical checks

- Development and test databases were recreated successfully.
- The full Rails suite passed: 46 tests, 206 assertions, 0 failures.
- Pre-import counts were 0 parking spots and 0 parking rates.
- Batch envelope, scope, source identities, required fields, coordinates,
  explicit support fields, boolean AI flags, price arrays, and removal of
  `period_label` passed pre-import checks.
- All mapped spot and rate candidates passed Rails validation.
- Post-import counts were 10 parking spots and 35 parking rates.
- All ten composite source identities matched exactly.
- Every mapped scalar, JSON, AI, nullable, provenance, lifecycle, and rate
  value matched the database.
- Every listing was active, `last_seen_at` matched the source observation
  time, `missing_since_at` remained null, and no orphan rates existed.
- Regenerating the manifest and batch in memory from the untouched normalized
  source produced the checked-in artifacts exactly.

## Selected records

| Source detail ID | Primary selection reason |
| --- | --- |
| `p-1165` | Normal temporary listing with multiple base rates |
| `p-109433` | No normalized rates |
| `p-100366` | AI notes |
| `p-102579` | AI vehicle restrictions |
| `p-103730` | Dimensions or displacement |
| `p-104292` | Reservation required |
| `p-105711` | Overnight or bounded pricing window |
| `p-107434` | Maximum or long-term rate |
| `p-107374` | Nullable or unknown booleans |
| `p-108324` | Deterministic sorted fallback |

The source run contained no record with `closed_days.ai: true`. This source
coverage gap is recorded in the selection manifest, and the tenth identity was
filled by the documented deterministic `detail_id` fallback.

## Manual reconciliation

For all ten identities, normalized source values were compared with the Rails
JSON and persisted rows. Names, addresses, coordinates, source timestamps,
rate counts, AI flags, and nullable values matched. The read-only verifier then
compared every mapper-owned spot attribute and every rate field with the
database representation.

Discrepancies: **0**
