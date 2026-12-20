import matplotlib.pyplot as plt

from telemetry.data import COLUMNS

SENSORS = [c for c in COLUMNS if c.startswith("s")]


def histogram_engine_lifetime(df, output_path):
    if df.empty:
        raise ValueError("No data to plot")

    engine_lifetimes = df.groupby("unit")["cycle"].max()

    figure, chart = plt.subplots()
    chart.hist(engine_lifetimes)
    chart.set_xlabel("Engine Lifetime (cycles)")
    chart.set_ylabel("Number of Engines")
    chart.set_title("Engine Lifetime Distribution")

    figure.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(figure)


def sensor_cycle_trend(df, sensor, engine, output_path):

    if sensor not in SENSORS:
        raise ValueError(f"Unknown sensor: {sensor}")

    sensor_lifetime = df.loc[df["unit"] == engine, ["cycle", sensor]].sort_values("cycle")
    if sensor_lifetime.empty:
        raise ValueError(f"Engine {engine} not found")

    figure, chart = plt.subplots()
    chart.plot(sensor_lifetime["cycle"], sensor_lifetime[sensor])
    chart.set_xlabel("Cycles")
    chart.set_ylabel(sensor)
    chart.set_title(f"Engine {engine}: {sensor} Values Over Cycles")

    figure.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(figure)
