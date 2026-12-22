# Database handler for telemetry service
import sqlite3
from pathlib import Path

from telemetry.data import ACTIVE_SENSORS

# Constant Values
BASELINE_CYCLES = 30

DEFAULT_DB_PATH = "data/telemetry.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def connect(path: str):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(path)


def create_schema(conn):
    conn.executescript(SCHEMA_PATH.read_text())


def load_readings(conn, df):
    conn.execute("DELETE FROM readings")
    df.to_sql("readings", conn, if_exists="append", index=False)


def compute_baselines(df, n_cycles=BASELINE_CYCLES):
    baseline_rows = df[df["cycle"] <= n_cycles]
    long_rows = baseline_rows.melt(id_vars="unit", value_vars=ACTIVE_SENSORS, var_name="sensor")

    groups = long_rows.groupby(["unit", "sensor"]).agg(
        mean=("value", "mean"),
        std=("value", "std"),
        n_cycles=("value", "count"),
    )
    return groups.reset_index()


def load_baselines(conn, baselines):
    conn.executescript("DELETE FROM baselines")
    baselines.to_sql("baselines", conn, if_exists="append", index=False)


def load_database(df, path=DEFAULT_DB_PATH):
    conn = connect(path)
    create_schema(conn)
    load_readings(conn, df)
    load_baselines(conn, compute_baselines(df))
    conn.commit()
    conn.close()
