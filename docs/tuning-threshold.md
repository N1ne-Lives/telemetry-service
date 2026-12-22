# Tuning Threshold

## Glossary

| Term | Meaning |
| --- | --- |
| Cycle | One step in an engine's operating life; each row of data is one cycle |
| Active sensor | One of the 14 sensors that vary enough to be useful |
| Baseline | An engine's mean and standard deviation per sensor over its first 30 cycles |
| Cutoff | How many standard deviations from the baseline mean a reading must exceed to count as unusual (default is 3) |
| Sensor violation | A reading after the baseline window that is more than the cutoff away from the baseline mean, in either direction |
| k | Minimum number of active sensors in violation on the same cycle to flag the engine |
| Engine flag | A cycle where at least k sensors are in violation |
| N | Number of consecutive flagged cycles needed to raise an alarm (default is 20) |
| Alarm cycle | First cycle of the flagged run + N - 1 |
| RUL | Remaining useful life: cycles left before failure (0 on the last cycle) |
| H | Healthy horizon: an alarm while RUL is above H is too early (fixed at 100) |
| False positive | An engine whose first alarm comes while RUL > H |
| Miss | An engine that reaches failure with no alarm |
| Lead time | Failure cycle minus alarm cycle, the time between an alarm and failure|
| Dev engines | The 30 engines used to choose settings |
| Test engines | The 70 engines held back for the final report |

## Decisions made before tuning

- **False positives in median lead time:** Excluded because early alarms artificially inflate the lead time
- **Winning rule:** Max false positives and misses is 1 each for 30 dev engines. Minimum lead time is 30 cycles. For values that pass, those whose neighboring values also pass get priority. If none pass, report the closest values.
- **Values to try:** Cutoff = 2.5, 3, 3.5; k = 2, 3, 4, 5; N = 5, 10, 15, 20; baseline length fixed at 30