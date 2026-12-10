from telemetry.data import load_train

FD001_Path = "~/projects/telemetry-service/data/raw/train_FD001.txt"
df = load_train(FD001_Path)
print(f"Successfully loaded train_FD001.txt at \'{FD001_Path}\'")
print("-"*100, end = "\n")

print("train_FD001.txt columns:")
print(df.columns)
print("-"*100, end = "\n")

print("train_FD001.txt cycles:")
print(df["cycle"].unique())
print("-"*100, end = "\n")

print("df.shape:")
print(df.shape)
print("-"*100, end = "\n")

print("df.head():")
print(df.head())
print("-"*100, end = "\n")

print("Engine count:")
print("engines:", df["unit"].nunique())
print("-"*100, end = "\n")

print("Engine Cycle Lifetime Info:")
print(df.groupby("unit")["cycle"].max().describe())
print("-"*100, end = "\n")

print("Engine cycle count (lifetime):")
print(df.groupby("unit")["cycle"].max())
print("-"*100, end = "\n")

print("Engine with longest lifetime:")
print(df.groupby("unit")["cycle"].max().idxmax())
print("-"*100, end = "\n")

print("Sensor 2 mean for all engines across all cycles:")

print(f"Total Sensor 2 mean: {df['s2'].mean()}")
print("-"*100, end = "\n")

"""
print("Engines where cycle is greater than 200:")
for unit, group in df.groupby("unit"):
    if group["cycle"].max() > 200:
        index = group["cycle"].idxmax()
        print(f"Engine {unit}: {group['cycle'].max()} cycles")
        print(df.loc[index])
"""
        
