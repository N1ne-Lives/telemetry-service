# Test Data for telemetry-service.
import numpy as np
import pandas as pd
import pytest
from typer.testing import CliRunner

from telemetry.cli import app
from telemetry.data import (
    ACTIVE_SENSORS,
    COLUMNS,
    DEV_SPLIT_SEED,
    SENSORS,
    add_RUL,
    add_STD,
    split_engines,
    summarize,
    validate,
)
from telemetry.plots import histogram_engine_lifetime, sensor_cycle_trend

runner = CliRunner()


# Create dataframe with 26 columns; 5 cycles for engine 1 and 4 cycles for engine 2
@pytest.fixture
def good_data():
    rows = []
    np.random.seed(0)
    # Create 5 cycles for engine 1 and 4 cycles for engine 2
    for unit, n in [(1, 5), (2, 4)]:
        for cycle in range(1, n + 1):
            rows.append([unit, cycle, *np.random.randn(24)])
    return pd.DataFrame(rows, columns=COLUMNS)


def test_split_engines():
    rows = []
    np.random.seed(0)
    # Create 10 engines with 5 cycles each
    for unit in range(1, 11):
        for cycle in range(1, 6):
            rows.append([unit, cycle, *np.random.randn(24)])
    df = pd.DataFrame(rows, columns=COLUMNS)
    dev_df, test_df = split_engines(df, DEV_SPLIT_SEED)
    # Check that the split is approximately 70/30
    assert len(dev_df["unit"].unique()) == 3
    assert len(test_df["unit"].unique()) == 7
    # Check seed reproducibility for dev engines
    dev_df_repeat, _ = split_engines(df, DEV_SPLIT_SEED)
    assert set(dev_df["unit"].unique()) == set(dev_df_repeat["unit"].unique())


def test_valid_data_passes(good_data):
    assert validate(good_data) is None  # No exception raised, validation passed


# test for missing column
def test_missing_column_fails(good_data):
    df_missing_column = good_data.drop(columns=["op1"])
    with pytest.raises(ValueError, match="Column mismatch") as exc_info:
        validate(df_missing_column)
    message = str(exc_info.value)
    assert "Missing: ['op1']" in message


# test for extra column
def test_extra_column_fails(good_data):
    df_extra_column = good_data.assign(junk=0)
    with pytest.raises(ValueError, match="Column mismatch") as exc_info:
        validate(df_extra_column)
    message = str(exc_info.value)
    assert "extra: ['junk']" in message


# test for null values
def test_null_values_fails(good_data):
    df_null_values = good_data.copy()
    df_null_values.loc[2, "s3"] = np.nan
    with pytest.raises(ValueError, match="Null values in columns") as exc_info:
        validate(df_null_values)
    message = str(exc_info.value)
    assert "Null values in columns: ['s3']" in message


# test for first cycle skipping
def test_first_cycle_skipping_fails(good_data):
    df_first_cycle_skipping = good_data.copy()
    df_first_cycle_skipping.loc[df_first_cycle_skipping["unit"] == 2, "cycle"] += 1
    with pytest.raises(ValueError, match="Cycles missing") as exc_info:
        validate(df_first_cycle_skipping)
    message = str(exc_info.value)
    assert "Cycles missing: [[2, [1]]]" in message
    assert "Duplicate cycles found" not in message


# test for cycle skipping
def test_cycle_skipping_fails(good_data):
    df_cycle_skipping = good_data.drop(index=2)  # Remove cycle 3 for engine 1
    with pytest.raises(ValueError, match="Cycles missing") as exc_info:
        validate(df_cycle_skipping)
    message = str(exc_info.value)
    assert "Cycles missing: [[1, [3]]]" in message
    assert "Duplicate cycles found" not in message


# test for duplicate cycles
def test_duplicate_cycles_fails(good_data):
    df_duplicate_cycles = good_data.copy()
    df_duplicate_cycles = pd.concat(
        [df_duplicate_cycles, df_duplicate_cycles.iloc[[0]]], ignore_index=True
    )
    with pytest.raises(ValueError, match="Duplicate cycles found") as exc_info:
        validate(df_duplicate_cycles)
    message = str(exc_info.value)
    assert "engine(s): [1]" in message
    assert "Cycles missing" not in message


# test for RUL column addition
def test_rul_column_added(good_data):
    df_with_rul = add_RUL(good_data)
    assert df_with_rul[df_with_rul["unit"] == 1]["RUL"].tolist() == [4, 3, 2, 1, 0]
    assert df_with_rul[df_with_rul["unit"] == 2]["RUL"].tolist() == [3, 2, 1, 0]


# test RUL does not modify input
def test_rul_does_not_modify_input(good_data):
    add_RUL(good_data)
    assert "RUL" not in good_data.columns


def test_add_std_matches_numpy(good_data):
    out = add_STD(good_data)
    engine1 = good_data.loc[good_data["unit"] == 1, "s3"].to_numpy()
    expected = np.std(engine1, ddof=1)
    actual = out.loc[out["unit"] == 1, "STD_s3"].iloc[0]
    assert actual == pytest.approx(expected)


def test_add_std_columns(good_data):
    out = add_STD(good_data)
    assert list(out.columns) == ["unit"] + [f"STD_{s}" for s in SENSORS]
    assert out["unit"].tolist() == [1, 2]


def test_add_std_does_not_modify_input(good_data):
    before = good_data.copy()
    add_STD(good_data)
    pd.testing.assert_frame_equal(good_data, before)


def test_active_sensors():
    constant_or_noise = {"s1", "s5", "s6", "s10", "s16", "s18", "s19"}
    assert len(ACTIVE_SENSORS) == 14
    assert set(SENSORS) - set(ACTIVE_SENSORS) == constant_or_noise


def test_histogram_plot_writes_file(good_data, tmp_path):
    out = tmp_path / "x.png"
    histogram_engine_lifetime(good_data, out)
    assert out.exists()
    assert out.stat().st_size > 0


def test_sensor_plot_writes_file(good_data, tmp_path):
    out = tmp_path / "x.png"
    sensor_cycle_trend(good_data, "s2", 1, out)
    assert out.exists()
    assert out.stat().st_size > 0


def test_histogram_empty_raises(good_data, tmp_path):
    out = tmp_path / "x.png"
    with pytest.raises(ValueError):
        histogram_engine_lifetime(good_data.iloc[0:0], out)
    assert not out.exists()


def test_unknown_sensor_raises(good_data, tmp_path):
    out = tmp_path / "x.png"
    with pytest.raises(ValueError, match="Unknown sensor"):
        sensor_cycle_trend(good_data, "s99", 1, out)
    assert not out.exists()


def test_unknown_engine_raises(good_data, tmp_path):
    out = tmp_path / "x.png"
    with pytest.raises(ValueError, match="Engine 999 not found"):
        sensor_cycle_trend(good_data, "s2", 999, out)
    assert not out.exists()


# Test summarize(df) in data.py works
def test_summarize_known_values(good_data):
    result = summarize(good_data)
    assert result == {
        "engine_count": 2,
        "row_count": 9,
        "lifetime_min": 4,
        "lifetime_mean": 4.5,
        "lifetime_max": 5,
    }


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "summarize" in result.output and "plot" in result.output


def test_cli_summarize(good_data, tmp_path):
    path = tmp_path / "data.txt"
    good_data.to_csv(path, sep=" ", header=False, index=False)
    result = runner.invoke(app, ["summarize", str(path)])
    assert result.exit_code == 0
    assert "engine_count: 2" in result.output


def test_cli_plot_unknown_engine(good_data, tmp_path):
    data_path = tmp_path / "data.txt"
    good_data.to_csv(data_path, sep=" ", header=False, index=False)
    out = tmp_path / "x.png"
    result = runner.invoke(app, ["plot", str(data_path), "--unit", "999", "--out", str(out)])
    assert result.exit_code == 1
    assert "Engine 999 not found" in result.output
    assert not out.exists()


def test_cli_summarize_missing_file(tmp_path):
    result = runner.invoke(app, ["summarize", str(tmp_path / "bad_missing_DONT_BE_HERE.txt")])
    assert result.exit_code == 1
    assert "File not found" in result.output
