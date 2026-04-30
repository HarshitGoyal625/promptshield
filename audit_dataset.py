import pandas as pd

df = pd.read_csv("balanced_dataset.csv")

print("Shape:", df.shape)
print("\nColumns:")
print(df.columns)

print("\nLabel Counts:")
print(df["label"].value_counts())

print("\nCategory Counts:")
print(df["category"].value_counts())

# Missing text
print("\nMissing Text:", df["text"].isna().sum())

# Empty text
empty = (df["text"].astype(str).str.strip() == "").sum()
print("Empty Text:", empty)

# Duplicate rows
dups = df["text"].duplicated().sum()
print("Duplicate Text Rows:", dups)

# Length stats
df["len"] = df["text"].astype(str).str.len()

print("\nLength Stats:")
print(df["len"].describe())

print("\nToo Short (<5 chars):", (df["len"] < 5).sum())
print("Too Long (>1000 chars):", (df["len"] > 1000).sum())

print("\nSample Rows:")
print(df["text"].sample(10, random_state=42).tolist())