# Telemetry Service
![CI](https://github.com/N1ne-Lives/telemetry-service/actions/workflows/ci.yml/badge.svg)
![Engine lifetimes](docs/images/engine-lifetimes.png)
![Sensor s2, engine 1](docs/images/sensor-cycle-trend.png)

This project uses NASA's published Commercial Modular Aero-Propulsion System Simulation (C-MAPSS) data to simulate engine testing and analysis.

***CURRENTLY IN PROGRESS*** (see below for progress timeline and current status)

## Highlights

To be added after v1.0.

## Progress Timeline

Version 0.1: Build (COMPLETED)
  - Repo, venv and continuous integration framework
  - Data download (train_FD001.txt from NASA's C-MAPSS)
  - 30 dev, 70 test engine data split

Version 0.2: Data Validation (COMPLETED)
  - Data loader and validator (flag cycle gaps, null and missing columns)
  - Validator sorts by (unit, cycle) before checking, so row order is not validated
  - Remaining Useful Life (RUL) establishment (0 on last cycle)

Version 0.3: SQL Framework
  - SQLite schema creation
  - Baseline table (1 row per engine and active sensor; should not change on later cycles)

Version 0.4: Sensor Monitoring
  - Detector for sensor violations and k-of-n anomalies
  - Establish k, cutoff, baseline length, and alarm streak length (N) using dev engine data

Version 0.5: API and Docker Integration
  - FastAPI endpoints established (<20 ms with precomputed flags)
  - Dockerfile created

Version 0.6: Data Reporting
  - Labels table created to hold info on sensor and engine state
  - Data report analyzes false positive rate (<= 5%), median lead cycles (>= 30) and miss rate (<= 5%)

Version 1.0: Continuous Integration & Lifecycle Management
  - Validate via ruff and pytest
  - Finalize README (key items: quickstart commands and architecture diagram)

Version 1.1: Bonus Analytics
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
- Anomaly tuning rationale and sensor violation thresholds: `docs/tuning-threshold.md`, to be created after Version 0.4.

## Notes

- Repository uses SHA-256; CI has to use a manual checkout step.