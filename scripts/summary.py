from telemetry.data import load_train

df = load_train("data/raw/train_FD001.txt")
print(df.shape)
print(df.head())
print("engines:", df["unit"].nunique())
print(df.groupby("unit")["cycle"].max().describe())
