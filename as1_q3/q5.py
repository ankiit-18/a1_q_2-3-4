import pandas as pd

# Classify change magnitude and record agreement
df = pd.read_csv("lab2_dataset_with_change_magnitude.csv")
df["Semantic_class"] = df["Semantic_Similarity"].apply(lambda x: "Minor" if x >= 0.80 else "Major")
df["Token_class"] = df["Token_Similarity"].apply(lambda x: "Minor" if x >= 0.75 else "Major")
df["Classes_Agree"] = df.apply(lambda row: "YES" if row["Semantic_class"] == row["Token_class"] else "NO", axis=1)
df.to_csv("lab2_dataset_with_classification.csv", index=False)

print("✅ Added Semantic_class, Token_class, and Classes_Agree columns!")
