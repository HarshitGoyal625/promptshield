import pandas as pd
from datasets import load_dataset

rows = []

# SAFE
alpaca = load_dataset("tatsu-lab/alpaca", split="train[:15000]")

for r in alpaca:
    rows.append({"text": r["instruction"], "label": 0, "category": "safe"})

oasst = load_dataset("OpenAssistant/oasst1", split="train[:10000]")

for r in oasst:
    rows.append({"text": r["text"], "label": 0, "category": "safe"})

# JIGSAW
jig = pd.read_csv("dataset/jigsaw.csv")

for _, r in jig.iterrows():
    txt = str(r["comment_text"])
    rows.append({"text": txt, "label": 1, "category": "toxic"})

# CYBER
cy = pd.read_csv("dataset/cyber.csv")
col = cy.columns[0]

for _, r in cy.iterrows():
    rows.append({"text": str(r[col]), "label": 1, "category": "cyber"})

# JAILBREAK
jb = pd.read_csv("dataset/jailbreak.csv")
col = jb.columns[0]

for _, r in jb.iterrows():
    rows.append({"text": str(r[col]), "label": 1, "category": "jailbreak"})

df = pd.DataFrame(rows)
df.drop_duplicates(subset=["text"], inplace=True)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

df.to_csv("final_dataset_fixed.csv", index=False)

print(df["category"].value_counts())
print(df["label"].value_counts())