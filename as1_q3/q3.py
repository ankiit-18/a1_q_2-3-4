
import pandas as pd
from radon.metrics import mi_visit
from radon.complexity import cc_visit
from radon.raw import analyze

# Load dataset
print("Loading dataset...")
df = pd.read_csv("bug_fixing_files3.csv")

def compute_metrics(source_code: str):
    """Compute MI, average CC, and LOC for given source code."""
    try:
        # Maintainability Index
        mi_score = mi_visit(source_code, True)
        
        # Cyclomatic Complexity (average per function/class, fallback to 0 if none)
        cc_blocks = cc_visit(source_code)
        if cc_blocks:
            avg_cc = sum(block.complexity for block in cc_blocks) / len(cc_blocks)
        else:
            avg_cc = 0
        
        # Lines of Code
        raw_metrics = analyze(source_code)
        loc = raw_metrics.loc  # total LOC
    except Exception:
        # If code is empty/invalid, assign 0
        mi_score, avg_cc, loc = 0, 0, 0
    return mi_score, avg_cc, loc

# Apply metrics before and after
df[["MI_Before", "CC_Before", "LOC_Before"]] = df["source_before"].apply(lambda x: pd.Series(compute_metrics(str(x))))
df[["MI_After", "CC_After", "LOC_After"]]   = df["source_after"].apply(lambda x: pd.Series(compute_metrics(str(x))))

# Compute changes
df["MI_Change"] = df["MI_After"] - df["MI_Before"]
df["CC_Change"] = df["CC_After"] - df["CC_Before"]
df["LOC_Change"] = df["LOC_After"] - df["LOC_Before"]

# Save updated dataset
df.to_csv("lab2_dataset_with_metrics.csv", index=False)

print("✅ Structural metrics computed and saved to lab2_dataset_with_metrics.csv")
