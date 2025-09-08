from pydriller import Repository
import pandas as pd
import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch
from groq import Groq
"""Extract file-level changes from bug-fix commits and generate concise messages."""

# Load Groq API key
try:
    from secret import api_key as _api_key
    api_key = _api_key
except Exception:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing Groq API key. Set env var GROQ_API_KEY or create secret.py with api_key='YOUR_KEY'."
        )

# Load CommitPredictorT5 model
print("Loading CommitPredictorT5 model...")
tokenizer = AutoTokenizer.from_pretrained("mamiksik/CommitPredictorT5")
model = AutoModelForSeq2SeqLM.from_pretrained("mamiksik/CommitPredictorT5")
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

# Load bug-fixing commits
bugfix_df = pd.read_csv("bug_fixing_commits.csv")
bugfix_hashes = set(bugfix_df["hash"].tolist())

rows = []

# Groq client
groq_client = Groq(api_key=api_key)

def safe_truncate(text, max_chars=4000):
    return text[:max_chars] + "\n...[TRUNCATED]..." if len(text) > max_chars else text

def groq_commit_message(prompt):
    prompt = safe_truncate(prompt, max_chars=4000)
    chat_completion = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an expert software engineer with a strong focus on crafting clear, concise, and precise commit messages."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=150
    )
    return chat_completion.choices[0].message.content.strip()

# Traverse only bug-fix commits and infer file-level messages
x = 0
for commit in Repository("https://github.com/huggingface/datasets").traverse_commits():
    if commit.hash in bugfix_hashes:
        file_tags = []
        x = x + 1
        if x == 50:
            break
        for file in commit.modified_files:
            diff = file.diff if file.diff else ""
            llm_input = f"Diff for {file.filename}:\n{diff}\n"

            inputs = tokenizer.encode(llm_input, return_tensors="pt", max_length=512, truncation=True).to(device)
            with torch.no_grad():
                output = model.generate(inputs, max_new_tokens=64)

            llm_interface_message = tokenizer.decode(output[0], skip_special_tokens=True)
            file_tags.append(f"{file.filename}: {llm_interface_message}")

            rows.append({
                "hash": commit.hash,
                "message": commit.msg,
                "filename": file.filename,
                "source_before": file.source_code_before,
                "source_after": file.source_code,
                "diff": diff,
                "llm_inference_fix_type": llm_interface_message,
                "rectified_message": ""
            })

        # Rectify commit message using Groq across files
        files_joined = "\n".join(file_tags)
        files_joined = safe_truncate(files_joined, 3000)
        combined_prompt = (
            f"Original Commit Message:\n{safe_truncate(commit.msg, 500)}\n\n"
            f"File-level Changes (format: <filename>: <generated change message>):\n"
            f"{files_joined}\n\n"
            f"Task: Generate a concise and accurate commit message summarizing all changes. "
            f"Respond with a single-line commit message only."
        )


        try:
            rectified_commit_msg = groq_commit_message(combined_prompt)
        except Exception as e:
            rectified_commit_msg = f"[ERROR: {e}]"

        for row in rows:
            if row["hash"] == commit.hash:
                row["rectified_message"] = rectified_commit_msg

# Save results
df = pd.DataFrame(rows)
df.to_csv("bug_fixing_files4.csv", index=False)

print("Saved bug-fixing file-level info with rectified messages to bug_fixing_files.csv")
