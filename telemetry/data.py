"""Imports C-MAPSS Data into a DataFrame"""

import pandas as pd

#Contains 26 columns: unit number, cycle, 3 operating settings and 21 sensors
COLUMNS = ["unit", "cycle", "op1", "op2", "op3"] + [f"s{i}" for i in range(1, 22)]

def load_train(path: str) -> pd.DataFrame:
     """Load a C-MAPSS training file into a DataFrame."""
     return pd.read_csv(path, sep = r"\s+", header = None, names = COLUMNS)
           
