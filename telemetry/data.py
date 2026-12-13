"""Imports C-MAPSS Data into a DataFrame"""

import pandas as pd

# Contains 26 columns: unit number, cycle, 3 operating settings and 21 sensors
COLUMNS = ["unit", "cycle", "op1", "op2", "op3"] + [f"s{i}" for i in range(1, 22)]

# Loads a C-MAPSS training file into a DataFrame
def load_train(path: str) -> pd.DataFrame:
    return pd.read_csv(path, sep=r"\s+", header=None, names=COLUMNS)

def split_engines(df, seed):
    """Splits the engines into train and test sets based on a random seed"""
    np.random.seed(seed)
    engines = df["unit"].unique()
    np.random.shuffle(engines)
    split = int(len(engines) * 0.7)
    dev_engines = engines[:split]
    test_engines = engines[split:]
    dev_df = df[df["unit"].isin(dev_engines)]
    test_df = df[df["unit"].isin(test_engines)]
    return dev_df, test_df

# Validates data for three failure types: missing columns, any null values, or cycle skipping
def validate(df):

    # Normalize df format for analysis
    df = df.sort_values(["unit", "cycle"])

    # Check for missing/extra columns
    missing = set(COLUMNS) - set(df.columns)
    extra = set(df.columns) - set(COLUMNS)
    if missing or extra:
        raise ValueError(f"Column mismatch. Missing: {sorted(missing)}, extra: {sorted(extra)}")

    # Hold errors in string format
    errors = []

    # Check for null values
    if df.isnull().any().any():
        cols = df.columns[df.isnull().any()].tolist()
        errors.append(f"Null values in columns: {cols}")

    # Check for start of cycle skipping
    first_engine = df.groupby("unit")["cycle"].min()
    start_cycle_skipping = first_engine[first_engine != 1].index.tolist()
    if start_cycle_skipping:
        errors.append(f"First cycle skipped for engine(s): {start_cycle_skipping}")

    # Check for cycle skipping
    step = df.groupby("unit")["cycle"].diff()
    cycle_skipping = df.loc[step.notna() & (step != 1), "unit"].unique().tolist()
    if cycle_skipping:
        errors.append(f"Cycle skipping found for engine(s): {cycle_skipping}")

    missing_cycles = []
    for unit, cycles in df.groupby("unit")["cycle"]:
        observed = cycles.dropna()
        if observed.empty:
            continue

        expected = set(range(1, int(observed.max()) + 1))
        missing = sorted(expected - set(observed))

        if missing:
            missing_cycles.append([int(unit), missing])

    if missing_cycles:
        errors.append(f"Cycles missing: {missing_cycles}")

    # Report errors
    if errors:
        raise ValueError("; ".join(errors))

# Add remaining useful life (RUL) column to DataFrame
# This is only valid for training data, since test data will not have max cycle values
def add_RUL(df):
    df = df.copy()
    df["RUL"] = df.groupby("unit")["cycle"].transform(max) - df["cycle"]
    return df