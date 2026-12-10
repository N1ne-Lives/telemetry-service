# Telemetry Service

This project uses NASA's published Commercial Modular Aero-Propulsion System Simulation (C-MAPSS) data to simulate engine testing and analysis. 

***CURRENTLY IN PROGRESS*** (see below for progress timeline and current status)

## Highlights

## Progress Timeline
v1 - Build:
  a. Repo, venv and continuous integration framework
  b. Data download (FD_0001.txt from NASA's C-MAPSS)
  c. 30-70 engine data split between dev and test data
v2 - Data Validation:
  a. Data loader and validator (flag cycle gaps, null and missing columns)
  b. Remaining Useful Life (RUL) establishment (0 on last cycle)
v3 - SQL Framework:
  a. SQLite schema creation
  b. Baseline table (1 row per engine and active sensor; should not change on later cycles)
v4 - Sensor Monitoring:
  a. Detector for sensor violations and k-of-n anomalies
  b. Tune k, cutoff, and baseline length using dev engine data
v5 - API and Docker Integration:
  a. FastAPI endpoints established (<20 ms with precomputed flags)
  b. Dockerfile created
v6 - Data Reporting:
  a. Labels table created to hold info on sensor and engine state
  b. Data report analyzes false positive rate (<= 5%), median lead cycles (<= 30) and miss rate (<= 5%)
v7 - Continuous Integration & Lifecycle Management
  a. Validate via ruff and pytest
  b. Finalize README (key items: quickstart commands and architecture diagram)
v8 - Bonus Analytics:
  a. Tuned cutoffs for each sensor instead of a shared cutoff and k
  b. Sensor health endpoint
  
