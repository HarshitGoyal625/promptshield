import pandas as pd
import re

df = pd.read_csv("balanced_fixed.csv")

def clean_text(t):
    t = str(t)

    try:
        t = t.encode("latin1").decode("utf-8")
    except:
        pass

    t = re.sub(r'\s+', ' ', t).strip()
    t = t[:512]

    return t

df["text"] = df["text"].apply(clean_text)

# Remove only truly short junk
df = df[df["text"].str.len() >= 8]

df.drop_duplicates(subset=["text"], inplace=True)

df = df.sample(frac=1, random_state=42).reset_index(drop=True)

print(df["category"].value_counts())
print(df["label"].value_counts())

df.to_csv("clean_final.csv", index=False)

print("Saved clean_final.csv")