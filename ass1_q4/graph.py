"""Analyze CSV of diff comparisons and visualize mismatches by file type."""
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("diff_comparison_results.csv")

total = len(df)
mismatches = df[df["Discrepancy"] == "Yes"]
matches = df[df["Discrepancy"] == "No"]

agg = df.groupby(["file_type", "Discrepancy"]).size().unstack(fill_value=0)
print("Counts by file type and discrepancy:")
print(agg)

def count_mismatch_for(ft):
    return len(df[(df.file_type==ft) & (df.Discrepancy=="Yes")])

print("Mismatches for SOURCE files:", count_mismatch_for("SOURCE"))
print("Mismatches for TEST files:", count_mismatch_for("TEST"))
print("Mismatches for README files:", count_mismatch_for("README"))
print("Mismatches for LICENSE files:", count_mismatch_for("LICENSE"))

# Bar plot for selected file types
agg_plot = agg.loc[["SOURCE","TEST","README","LICENSE"]].fillna(0)
agg_plot.plot(kind="bar", stacked=False)
plt.title("Myers vs Histogram: match vs mismatch by file type")
plt.xlabel("File Type")
plt.ylabel("Count")
plt.tight_layout()
plt.show()
