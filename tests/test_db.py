# Test db for telemetry-service

import sqlite3

import numpy as np
import pandas as pd

from telemetry.data import ACTIVE_SENSORS, COLUMNS
from telemetry.db import compute_baselines, load_database


def make_data(n_cycles=35):
    rng = np.random.default_rng(0)
    rows = [
        [unit, cycle, *rng.normal(size=24)] for unit in (1, 2) for cycle in range(1, n_cycles + 1)
    ]
    return pd.DataFrame(rows, columns=COLUMNS)


# 2 engines x 35 cycles = 70 rows of sensor readings
def test_load_database_row_counts(tmp_path):
    path = tmp_path / "test.db"
    load_database(make_data(), path)

    conn = sqlite3.connect(path)
    assert conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0] == 70
    conn.close()


# changes to cycles after the first 30 should not change baseline
def test_baseline_ignores_later_cycles():
    df = make_data()
    changed = df.copy()
    changed.loc[changed["cycle"] > 30, ACTIVE_SENSORS] = 999.0
    pd.testing.assert_frame_equal(compute_baselines(df), compute_baselines(changed))


def test_reload_does_not_duplicate(tmp_path):
    path = tmp_path / "test.db"
    load_database(make_data(), path)
    load_database(make_data(), path)
    conn = sqlite3.connect(path)
    assert conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0] == 70
    assert conn.execute("SELECT COUNT(*) FROM baselines").fetchone()[0] == 28
