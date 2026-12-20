import sys
from pathlib import Path

from telemetry.data import add_RUL, add_STD, load_train, split_engines, validate
from telemetry.plots import histogram_engine_lifetime, sensor_cycle_trend

DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "train_FD001.txt"
PLOTS_DIR = Path(__file__).resolve().parents[1] / "docs" / "images"

SEPARATOR = "-" * 100


def main(FD001_path):

    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_train(FD001_path)
    print(f"Successfully loaded train_FD001.txt at '{FD001_path}'")
    print(SEPARATOR)

    # Validate data for missing/extra columns, null values, duplicate cycles, and missing cycles
    print("Data validation passed")
    validate(df)
    print(SEPARATOR)

    df = add_RUL(df)  # Add remaining useful life (RUL) column to DataFrame
    print("RUL min:", df["RUL"].min())
    print("RUL max:", df["RUL"].max())
    print("Rows with RUL == 0:", (df["RUL"] == 0).sum())
    assert (df["RUL"] == 0).sum() == df["unit"].nunique(), "Each engine should end at RUL 0"
    print("Added RUL column to DataFrame")
    print(SEPARATOR)

    # expect 30 and 70
    dev_df, test_df = split_engines(df, seed=42)
    print(
        f"Development engines: {dev_df['unit'].nunique()} \nTest engines: {test_df['unit'].nunique()}"
    )

    print("train_FD001.txt columns:")
    print(df.columns)
    print(SEPARATOR)

    print("train_FD001.txt cycles:")
    print(df["cycle"].unique())
    print(SEPARATOR)

    print("df.shape:")
    print(df.shape)
    print(SEPARATOR)

    print("df.head():")
    print(df.head())
    print(SEPARATOR)

    print("Engine count:")
    print("engines:", df["unit"].nunique())
    print(SEPARATOR)

    print("Engine Cycle Lifetime Info:")
    print(df.groupby("unit")["cycle"].max().describe())
    print(SEPARATOR)

    print("Engine cycle count (lifetime):")
    print(df.groupby("unit")["cycle"].max())
    print(SEPARATOR)

    print("Engine with longest lifetime:")
    print(df.groupby("unit")["cycle"].max().idxmax())
    print(SEPARATOR)

    print("Sensor 2 mean for all engines across all cycles:")

    print(f"Total Sensor 2 mean: {df['s2'].mean()}")
    print(SEPARATOR)

    """
    print("Engines where cycle is greater than 200:")
    for unit, group in df.groupby("unit"):
        if group["cycle"].max() > 200:
            index = group["cycle"].idxmax()
            print(f"Engine {unit}: {group['cycle'].max()} cycles")
            print(df.loc[index])
    """

    std_table = add_STD(df)
    print(f"Sensor std table shape: {std_table.shape}")  # expect (100, 22)
    print(std_table.iloc[:, 1:].mean().round(4))  # average STD per sensor
    print(SEPARATOR)

    std_table = add_STD(dev_df)
    print(f"Sensor std table shape (DEV ENGINES ONLY): {std_table.shape}")  # expect (100, 22)
    print(std_table.iloc[:, 1:].mean().round(4))  # average STD per sensor
    print(SEPARATOR)

    histogram_engine_lifetime(df, PLOTS_DIR / "engine-lifetimes.png")
    print(f"Engine lifetime histogram added at {PLOTS_DIR / 'engine-lifetimes.png'}")
    print(SEPARATOR)

    sensor_cycle_trend(df, "s2", 1, PLOTS_DIR / "sensor-cycle-trend.png")
    print(f"Sensor cycle trend for Engine 1: s2 added at {PLOTS_DIR / 'sensor-cycle-trend.png'}")
    print(SEPARATOR)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    main(path)
