# Telemetry Service
![CI](https://github.com/N1ne-Lives/telemetry-service/actions/workflows/ci.yml/badge.svg)

This project uses NASA's published Commercial Modular Aero-Propulsion System Simulation (C-MAPSS) data to simulate engine testing and analysis. 

***CURRENTLY IN PROGRESS*** (see below for progress timeline and current status)

## CLI Usage Commands

Data: download the C-MAPSS zip from NASA's "CMAPSS Jet Engine Simulated Data" page (data.nasa.gov/dataset/cmapss-jet-engine-simulated-data), unzip it, and copy `train_FD001.txt` into `data/raw/`.

Run from the repo root with the virtual environment active:

```bash
python -m telemetry.cli --help
python -m telemetry.cli summarize data/raw/train_FD001.txt
python -m telemetry.cli plot data/raw/train_FD001.txt --unit 1 --sensor s2
python -m telemetry.cli load-db data/raw/train_FD001.txt
```


| Command | What it does | Options |
| --- | --- | --- |
| `summarize PATH` | Validates a C-MAPSS training file and prints engine count, row count and lifetime statistics | none |
| `plot PATH` | Saves a sensor vs. cycles plot for one engine and sensor | `--unit` (default 1), `--sensor` (default `s2`), `--out` (default `plot.png`) |
| `load-db PATH` | Validates the file and loads readings and baselines into SQLite | `--db` (default `data/telemetry.db`) |

Example output of `summarize`:

```text
engine_count: 100
row_count: 20631
lifetime_min: 128
lifetime_mean: 206.31
lifetime_max: 362
```

Invalid input (missing path, failed validation, unknown engine or sensor) prints an error message and exits with code 1.

### Example queries

After running `load-db`, you can run the example queries. This needs the SQLite command-line tool (optional):

```bash
sudo apt install sqlite3
sqlite3 -header -column data/telemetry.db < sql/examples.sql
```

## Observations

![Engine lifetimes](docs/images/engine-lifetimes.png)

Engine lifetimes in FD001 range from 128 to 362 cycles (mean about 206), so engine lifetime has a large variance.

![Sensor s2, engine 1](docs/images/sensor-cycle-trend.png)

Sensor `s2` for engine 1 drifts steadily as the engine degrades toward failure.

## Highlights

To be added after v1.0.

## Progress Timeline

Version 0.1: Build (Target: Dec 13, COMPLETED Dec 12)
  - Repo, venv and continuous integration framework
  - Data download (train_FD001.txt from NASA's C-MAPSS)
  - 30 dev, 70 test engine data split

Version 0.2: Data Validation (Target: Dec 20, COMPLETED Dec 21)
  - Data loader and validator (flag cycle gaps, null and missing columns)
  - Validator sorts by (unit, cycle) before checking, so row order is not validated
  - Remaining Useful Life (RUL) establishment (0 on last cycle)
  - Plots (engine lifetime histogram, sensor vs. cycle trend) and a CLI (`summarize`, `plot`)
  - Active sensor selection: 14 of 21 sensors kept (see `docs/design-notes.md`)

Version 0.3: SQL Framework (Target: Dec 27, COMPLETED Dec 22)
  - SQLite schema creation
  - Baseline table (1 row per engine and active sensor; should not change on later cycles)

Version 0.4: Sensor Monitoring (Target: Dec 27)
  - Detector for sensor violations and k-of-n anomalies
  - Establish k, cutoff, baseline length, and alarm streak length (N) using dev engine data

Version 0.5: API and Docker Integration (Target: Dec 30)
  - FastAPI endpoints established (<20 ms with precomputed flags)
  - Dockerfile created

Version 0.6: Data Reporting (Target: Jan 2)
  - Labels table created to hold info on sensor and engine state
  - Data report analyzes false positive rate (<= 5%), median lead cycles (>= 30) and miss rate (<= 5%)

Version 1.0: Continuous Integration & Lifecycle Management (Target: Jan 3)
  - Validate via ruff and pytest
  - Finalize README (key items: quickstart commands and architecture diagram)

Version 1.1: Bonus Analytics (Stretch, after v1.0)
  - Tuned cutoffs for each sensor instead of a shared cutoff and k
  - Sensor health endpoint

## Detection Definitions
- **Sensor Violations:** After initial 30 cycle baseline window passes, a sensor reading deviates from the engine's average baseline by more than the cutoff (3 standard deviations) in either direction.
- **Engine Flag:** For a given cycle, at least k of n active sensors must be throwing violations (k subject to tuning).
- **Alarm:** The engine flag is true for N consecutive cycles (N = 20, subject to tuning), where the number of k sensors can differ between cycles.
- **Lead Time:** Failure cycle (aka the engine's last cycle where RUL = 0) minus the alarm cycle, which starts at run start + N - 1.
- **Miss:** An engine with no confirmed alarm before failure. Counted in miss rate and excluded from lead time median calculation.
- **False Positive:** An engine whose first confirmed alarm should not have arisen because the engine was still healthy for some RUL horizon, e.g. an alarm while RUL > H cycles (H = 100, established before tuning).

## Success Targets

| Metric | Target |
| --- | --- |
| False positive rate | <= 5% |
| Miss rate | <= 5% |
| Median lead time before failure (TBD) | >= 30 cycles (TBD) |
| API latency (precomputed flags) (TBD) | < 20 ms (TBD) |

Note: Rates are measured per engine on the 70 test engines, so each engine is about 1.4 percentage points. A 5% target means at most 3 of 70 engines. Results are reported as counts with 95% binomial proportion confidence intervals using Wilson's method.


## Results

To be filled in during Version 1.0 implementation and committed report. All results will be reproducible from this repo.

## Current Limitations

- Simulated data from C-MAPSS only (no real flight telemetry)
- Only one subset of data (FD001)
- Rates are measured on 70 test engines (~1.4 points per engine), so confidence intervals are wide. Passing a target on this set suggests that the true average is below it.
- Tuning only used 30 dev engines so parameter choices are rough; simple settings that work across a range were chosen over finely tuned ones.
- Anomaly detection is rule-based; a trained model could be a follow-up.

## Project Docs

- TPM Brief: `docs/tpm-brief.md`
- Database schema: `docs/schema.md`
- Design notes (sensor selection, conventions): `docs/design-notes.md`
- Anomaly tuning rationale and sensor violation thresholds: `docs/tuning-threshold.md`, to be created after Version 0.4.

## Notes

- Repository uses SHA-256; CI has to use a manual checkout step.