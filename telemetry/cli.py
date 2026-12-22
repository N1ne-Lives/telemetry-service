import typer

from telemetry.data import load_train, summarize, validate
from telemetry.db import DEFAULT_DB_PATH, load_database
from telemetry.plots import sensor_cycle_trend

app = typer.Typer(help="Telemetry Service: Telemetry for NASA C-MAPSS engine data")


# Verifies the load train was given a valid path
def verify_load_data(path: str):
    try:
        df = load_train(path)
        validate(df)
    # If path isn't found
    except FileNotFoundError:
        typer.echo(f"File not found at {path}", err=True)
        raise typer.Exit(code=1)
    # If value error raised
    except ValueError as err:
        typer.echo(f"Invalid data: {err}", err=True)
        raise typer.Exit(code=1)

    return df


@app.command("summarize")
def summarize_command(path: str):
    """Print a summary of a C-MAPSS training file."""
    valid_df = verify_load_data(path)
    for key, value in summarize(valid_df).items():
        typer.echo(f"{key}: {value}")


@app.command("plot")
def plot_command(path: str, unit: int = 1, sensor: str = "s2", out: str = "plot.png"):
    """Save a sensor vs. cycles plot for one engine and sensor."""

    valid_df = verify_load_data(path)

    try:
        sensor_cycle_trend(valid_df, sensor, unit, out)
    except ValueError as err:
        typer.echo(f"Cannot plot: {err}", err=True)
        raise typer.Exit(code=1)

    typer.echo(f"Saved plot to {out}")


@app.command("load-db")
def load_db_command(path: str, db=DEFAULT_DB_PATH):
    """Load a C-MAPSS training file into a SQLite database."""
    load_database(verify_load_data(path), db)
    typer.echo(f"Saved database to {db}")


if __name__ == "__main__":
    app()
