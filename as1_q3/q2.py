import pandas as pd

# Minimal EDA over bug-fix dataset
df = pd.read_csv("bug_fixing_files3.csv")

total_commits = df["hash"].nunique()
total_files = df["filename"].nunique()
avg_files_per_commit = df.groupby("hash")["filename"].nunique().mean()
fix_type_distribution = df["llm_inference_fix_type"].value_counts()
most_common_files = df["filename"].value_counts().head(10)

# Derive extension then summarize top extensions
df["extension"] = df["filename"].str.split(".").str[-1]
most_common_extensions = df["extension"].value_counts().head(10)

print("===== Baseline Descriptive Statistics =====")
print(f"Total commits: {total_commits}")
print(f"Total distinct files: {total_files}")
print(f"Average modified files per commit: {avg_files_per_commit:.2f}\n")

print("Distribution of fix types (from LLM inference):")
print(fix_type_distribution, "\n")

print("Top 10 most frequently modified files:")
print(most_common_files, "\n")

print("Top 10 most frequently modified extensions:")
print(most_common_extensions)
