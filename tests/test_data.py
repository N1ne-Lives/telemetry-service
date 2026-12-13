# Test Data for telemetry-service. Uses a 26 column dataframe that asserts column names, with randomly generated data.

import numpy as np
import pandas as pd
import pytest

from telemetry.data import COLUMNS, add_RUL, validate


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


def test_print_good_data(good_data):
    print(good_data)


def test_valid_data_passes(good_data):
    validate(good_data)


# test for missing column, print error message
def test_missing_column_fails(good_data):
    df_missing_column = good_data.drop(columns=["op1"])
    with pytest.raises(ValueError, match="Column mismatch") as exc_info:
        validate(df_missing_column)
    print(exc_info.value)


# test for extra column, print error message
def test_extra_column_fails(good_data):
    df_extra_column = good_data.assign(junk=0)
    with pytest.raises(ValueError, match="Column mismatch") as exc_info:
        validate(df_extra_column)
    print(exc_info.value)


# test for null values, print error message
def test_null_values_fails(good_data):
    df_null_values = good_data.copy()
    df_null_values.loc[2, "s3"] = np.nan
    with pytest.raises(ValueError, match="Null values in columns") as exc_info:
        validate(df_null_values)
    print(exc_info.value)


# test for first cycle skipping, print error message
def test_first_cycle_skipping_fails(good_data):
    df_first_cycle_skipping = good_data.copy()
    df_first_cycle_skipping.loc[df_first_cycle_skipping["unit"] == 2, "cycle"] += 1
    with pytest.raises(ValueError, match="First cycle skipped for engine") as exc_info:
        validate(df_first_cycle_skipping)
    print(exc_info.value)


# test for cycle skipping, print error message
def test_cycle_skipping_fails(good_data):
    df_cycle_skipping = good_data.copy()
    df_cycle_skipping.drop(index=2, inplace=True)  # Remove cycle 3 for engine 1
    with pytest.raises(ValueError, match="Cycle skipping found for engine") as exc_info:
        validate(df_cycle_skipping)
    print(exc_info.value)


# test for RUL column addition
def test_rul_column_added(good_data):
    df_with_rul = add_RUL(good_data)
    print(df_with_rul)
