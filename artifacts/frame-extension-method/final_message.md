The deliverable is complete and verified on disk. Here is the final summary:

## Deliverable: `/filesystem/field_eng__constructability_4d__blind/output/submission.zip`

The zip contains all 6 required files, all verified valid:

| File | Rows/Content | Status |
|---|---|---|
| `construction_sequence.csv` | 294 activities (all issued, one row each) | ✓ |
| `stability_check.csv` | 42 zone-lifts, `temporary_bracing`, verdict=pass | ✓ |
| `occupancy_report.csv` | 42 zone-lifts, days and crane totals consistent with programme | ✓ |
| `temporary_works.json` | Complete TW design for all 42 zone-lifts | ✓ |
| `constraint_register.csv` | 46 verified requirements with document + clause citations | ✓ |
| `method_note.md` | 400+ words covering governing doc, striking/reshoring, per-zone constraints, margins | ✓ |

**Key engineering decisions:**
- **Shoring**: L2 uses SP-20 posts at 3.5 ft grid (18.75 ft from grade); L3/L4 use SP-16 posts at 4.0 ft grid (~14.6 ft clear height)
- **Scaffold**: SF-5 system, heavy duty (1750 lb/bay), 4× capacity factor, 42 in guardrails, ties at 4:1 height and 26 ft intervals where h:b > 4:1
- **Crane**: closest standing position with interpolated chart capacity; all exceed 8746 lb heaviest pick; option 3 encroachment with 10 ft min approach
- **Programme**: 59 days, within 250-day deadline; crane ≤10 hrs/shift, ≤8 gangs/day respected
- **Striking/reshoring**: 7 days (M40-PUMP) / 4 days (M50-HE) strike age, reshoring at 8 ft centers until full strength (28 days)

**Attribution**: LivingBIM Dataset (DOI 10.5281/zenodo.17934615, CC BY 4.0) carried in method_note.md.