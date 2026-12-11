#Test Data for telemetry-service. Uses a 26 column dataframe that asserts column names, with randomly generated data.

import pandas as pd
import numpy as np
import random as random

COLUMNS = ["unit", "cycle", "op1", "op2", "op3"] + [f"s{i}" for i in range(1, 22)]

df = pd.DataFrame(np.random.randn(10, 26), columns=COLUMNS)

print(df)