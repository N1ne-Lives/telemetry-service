# Design Notes

## Sensors

- Sensors are classified as 'active' if their standard deviation has zero relative variation (stdev = 0)
- Standard deviation computed using ddof = 1, same as pandas default
- Constant sensors: s1, s5, s10, s16, s18, s19
- 14 active sensors (`ACTIVE_SENSORS` in `telemetry/data.py`)
- s6 has standard deviation of 0.0010 and s15 has standard deviation of 0.0345; s6 excluded from constant sensors because it's near-constant
- Derived based on 30 dev engines using DEV_SPLIT_SEED = 42; matches all 100 engines
