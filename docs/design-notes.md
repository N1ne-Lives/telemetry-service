# Design Notes

## Sensors

- A sensor is active if it varies meaningfully - constant sensors (stdev = 0) and near-constant s6 are excluded
- Constant sensors: s1, s5, s10, s16, s18, s19
- s6 (stdev 0.0010) is excluded as near-constant; s15 (stdev 0.0345), the lowest-varying sensor kept, is about 35 times higher
- 14 active sensors (`ACTIVE_SENSORS` in `telemetry/data.py`)
- No active sensor has zero standard deviation in any engine's 30-cycle baseline (checked on all 100 engines)
- Standard deviation computed using ddof = 1, same as pandas default
- Derived based on 30 dev engines using DEV_SPLIT_SEED = 42; matches all 100 engines