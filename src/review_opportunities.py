
import json
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_PATH = BASE_DIR / "data" / "agent_response.json"
COMMENTS_PATH = BASE_DIR / "data" / "socialpulse_comments_synthetic.csv"

# Load the previous agent response
with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
    agent_result = json.load(file)

# Load original comments
comments_by_id = {}

with open(COMMENTS_PATH, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        comments_by_id[row["comment_id"]] = row["comment_text"]

# Display opportunity evidence
print("\n--- OPPORTUNITY EVIDENCE ---")

for opportunity in agent_result["opportunities"]:
    print(f"\n{opportunity['title']}")

    for comment_id in opportunity["supporting_evidence"]:
        comment_text = comments_by_id.get(comment_id)

        print(f"{comment_id}: {comment_text}")
