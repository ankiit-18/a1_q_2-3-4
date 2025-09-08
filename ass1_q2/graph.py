import pandas as pd
import matplotlib.pyplot as plt

# Load CSV with file-level records
df = pd.read_csv("bug_fixing_files.csv")

# Compute message mismatch (developer vs rectified)
df["message"] = df["message"].astype(str)
df["rectified_message"] = df["rectified_message"].astype(str)
df["mismatch"] = df["message"].str.strip().str.lower() != df["rectified_message"].str.strip().str.lower()

# Plot match vs mismatch counts
counts = df["mismatch"].value_counts()
plt.figure(figsize=(6,4))
counts.plot(kind="bar")
plt.xticks([0,1], ["Match", "Mismatch"], rotation=0)
plt.ylabel("Number of files")
plt.title("Developer vs Rectifier Message Alignment")
plt.show()
