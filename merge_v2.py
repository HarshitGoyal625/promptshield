import pandas as pd
old = pd.read_csv("clean_final.csv")
new = pd.read_csv("phase2_corrections.csv")
df = pd.concat([old, new])
df = df.drop_duplicates(subset=["text"])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)
df.to_csv("clean_final_v2.csv", index=False)
print(df.shape)