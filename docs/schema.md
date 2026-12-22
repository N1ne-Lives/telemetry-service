# Database Schema

SQLite database at `data/telemetry.db`, defined in `telemetry/schema.sql` and built with:

```bash
python -m telemetry.cli load-db data/raw/train_FD001.txt
```

Running it again replaces the rows in both tables.

## readings

One row per engine per cycle. Primary key: `(unit, cycle)`.

| Column | Type | Description |
| --- | --- | --- |
| unit | INTEGER | engine number |
| cycle | INTEGER | cycle number, starting at 1 |
| op1, op2, op3 | REAL | operating settings |
| s1 to s21 | REAL | sensor readings |

## baselines

One row per engine per active sensor (14 sensors, see `design-notes.md`). Primary key: `(unit, sensor)`.

| Column | Type | Description |
| --- | --- | --- |
| unit | INTEGER | engine number |
| sensor | TEXT | sensor name, such as `s2` |
| mean | REAL | mean over the baseline window |
| std | REAL | sample standard deviation (ddof = 1) over the window |
| n_cycles | INTEGER | number of cycles used |

The baseline window is cycles 1 through 30. Later cycles do not affect it.

## Row counts for FD001

| Table | Rows |
| --- | --- |
| readings | 20,631 |
| baselines | 1,400 |

Example queries are in `sql/examples.sql`.