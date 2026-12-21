"""Imports C-MAPSS Data into a DataFrame"""

import numpy as np
import pandas as pd

# Contains 26 columns: unit number, cycle, 3 operating settings and 21 sensors
COLUMNS = ["unit", "cycle", "op1", "op2", "op3"] + [f"s{i}" for i in range(1, 22)]

# Contains all 21 sensors
SENSORS = [c for c in COLUMNS if c.startswith("s")]

# 14 active sensors: excludes the constant sensors and near-constant s6 (see docs/design-notes.md)
ACTIVE_SENSORS = [
    "s2",
    "s3",
    "s4",
    "s7",
    "s8",
    "s9",
    "s11",
    "s12",
    "s13",
    "s14",
    "s15",
    "s17",
    "s20",
    "s21",
]

# Contains seed for 30/70 dev/test engine split
DEV_SPLIT_SEED = 42


# Loads a C-MAPSS training file into a DataFrame
def load_train(path: str) -> pd.DataFrame:
    return pd.read_csv(path, sep=r"\s+", header=None, names=COLUMNS)


def split_engines(df, seed=DEV_SPLIT_SEED):
    """Splits the engines into train and test sets based on a random seed"""
    rng = np.random.default_rng(seed)
    engines = rng.permutation(df["unit"].unique())
    split = int(len(engines) * 0.7)  # 30% for development, 70% for testing
    dev_engines = engines[split:]
    test_engines = engines[:split]
    dev_df = df[df["unit"].isin(dev_engines)]
    test_df = df[df["unit"].isin(test_engines)]
    return dev_df, test_df


# Validates data for four failure types
# Order: column check, null check, duplicate check, missing cycle check
def validate(df):

    # Check for missing/extra columns
    missing = set(COLUMNS) - set(df.columns)
    extra = set(df.columns) - set(COLUMNS)
    if missing or extra:
        raise ValueError(f"Column mismatch. Missing: {sorted(missing)}, extra: {sorted(extra)}")

    # Normalize df format for analysis
    df = df.sort_values(["unit", "cycle"])

    # Hold errors in string format
    errors = []

    # Check for null values
    if df.isnull().any().any():
        cols = df.columns[df.isnull().any()].tolist()
        errors.append(f"Null values in columns: {cols}")

    # Check for duplicate cycles for each engine
    repeated_cycles = df.duplicated(subset=["unit", "cycle"], keep=False)
    duplicate_engines = df.loc[repeated_cycles, "unit"].unique().tolist()
    if duplicate_engines:
        errors.append(f"Duplicate cycles found for engine(s): {duplicate_engines}")

    missing_cycles = []
    for unit, cycles in df.groupby("unit")["cycle"]:
        observed = cycles.dropna()
        if observed.empty:
            continue

        expected = set(range(1, int(observed.max()) + 1))
        gaps = sorted(expected - set(observed))

        if gaps:
            missing_cycles.append([int(unit), gaps])

    if missing_cycles:
        errors.append(f"Cycles missing: {missing_cycles}")

    # Report errors
    if errors:
        raise ValueError("; ".join(errors))


# Add remaining useful life (RUL) column to DataFrame
# This is only valid for training data, since test data will not have max cycle values
def add_RUL(df):
    df = df.copy()
    df["RUL"] = df.groupby("unit")["cycle"].transform("max") - df["cycle"]
    return df


def add_STD(df):
    return df.groupby("unit")[SENSORS].std().add_prefix("STD_").reset_index()


def summarize(df):
    lifetimes = df.groupby("unit")["cycle"].max()
    run_summary = {
        "engine_count": int(df["unit"].nunique()),
        "row_count": len(df),
        "lifetime_min": int(lifetimes.min()),
        "lifetime_mean": float(lifetimes.mean()),
        "lifetime_max": int(lifetimes.max()),
    }

    return run_summary
