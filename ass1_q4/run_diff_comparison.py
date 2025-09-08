"""Compare git diff outputs (Myers vs Histogram) across repos and save CSV."""
import os
import csv
import subprocess
from pydriller import Repository
from pathlib import Path
import pandas as pd

REPOS = [
    "/Users/ankitkumar/Desktop/ass1_q4/autogen",
    "/Users/ankitkumar/Desktop/ass1_q4/DeepSpeed",
    "/Users/ankitkumar/Desktop/ass1_q4/haystack"
]
OUTPUT_CSV = "diff_comparison_results.csv"
MAX_COMMITS_PER_REPO = 5000  # set to None to process all commits

GIT_DIFF_COMMON_OPTS = ["-w", "--ignore-blank-lines", "--unified=0"]

def run_git_diff(repo_path, parent_sha, commit_sha, file_path, algorithm):
    """Run git diff between parent and commit for one file using the given algorithm."""
    cmd = ["git", "-C", repo_path, "diff",
           "--diff-algorithm=" + algorithm] + GIT_DIFF_COMMON_OPTS + [parent_sha, commit_sha, "--", file_path]
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL)
        return out.decode("utf-8", errors="ignore")
    except subprocess.CalledProcessError as e:
        return e.output.decode("utf-8", errors="ignore") if e.output else ""

def normalize_diff_text(diff_text):
    """Normalize git diff text to enable reliable comparison."""
    if diff_text is None:
        return ""
    lines = diff_text.replace("\r\n", "\n").splitlines()
    normalized = []
    for ln in lines:
        if ln.startswith("diff --git") or ln.startswith("index ") or ln.startswith("+++") or ln.startswith("---"):
            continue
        if ln.startswith("@@"):
            continue
        normalized.append(ln.strip())
    return "\n".join(normalized)

CSV_FIELDS = [
    "repo", "old_file_path", "new_file_path",
    "commit_SHA", "parent_commit_SHA", "commit_message",
    "diff_myers", "diff_hist", "Discrepancy", "file_type"
]

def file_type_from_path(p):
    p = p.lower()
    if p.endswith("readme") or "readme" in Path(p).name.lower():
        return "README"
    if "license" in Path(p).name.lower() or "licence" in Path(p).name.lower():
        return "LICENSE"
    if "/test/" in p or "/tests/" in p or Path(p).name.lower().startswith("test_"):
        return "TEST"
    ext = Path(p).suffix.lower()
    if ext in [".py", ".java", ".js", ".ts", ".cpp", ".c", ".cs", ".go", ".kt", ".rs"]:
        return "SOURCE"
    return "OTHER"

with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f_out:
    writer = csv.DictWriter(f_out, fieldnames=CSV_FIELDS)
    writer.writeheader()

    for repo_path in REPOS:
        print(f"Processing repo: {repo_path}")
        count = 0
        for commit in Repository(repo_path).traverse_commits():
            if MAX_COMMITS_PER_REPO and count >= MAX_COMMITS_PER_REPO:
                break
            count += 1
            if not commit.parents:
                continue
            parent_sha = commit.parents[0]
            commit_sha = commit.hash
            commit_msg = commit.msg.strip().replace("\n", " ")

            for mod in commit.modified_files:
                oldp = mod.old_path or ""
                newp = mod.new_path or ""
                path_for_git = newp if newp else oldp
                if not path_for_git:
                    continue

                diff_myers_raw = run_git_diff(repo_path, parent_sha, commit_sha, path_for_git, "myers")
                diff_hist_raw = run_git_diff(repo_path, parent_sha, commit_sha, path_for_git, "histogram")

                diff_myers_norm = normalize_diff_text(diff_myers_raw)
                diff_hist_norm = normalize_diff_text(diff_hist_raw)

                discrepancy = "No" if diff_myers_norm == diff_hist_norm else "Yes"
                ftype = file_type_from_path(path_for_git)

                writer.writerow({
                    "repo": os.path.basename(repo_path),
                    "old_file_path": oldp,
                    "new_file_path": newp,
                    "commit_SHA": commit_sha,
                    "parent_commit_SHA": parent_sha,
                    "commit_message": commit_msg,
                    "diff_myers": diff_myers_norm,
                    "diff_hist": diff_hist_norm,
                    "Discrepancy": discrepancy,
                    "file_type": ftype
                })

print("Done. Results saved to", OUTPUT_CSV)
