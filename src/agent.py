
import json
import os
import csv
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from agent_models import (
    AgentResponse,
    validate_evidence_ids,
    validate_evidence_content
)
from agent_prompt import SYSTEM_PROMPT
from agent_schema import AGENT_OUTPUT_SCHEMA


# 1. Load environment variables
load_dotenv()

if not os.getenv("GEMINI_API_KEY"):
    raise ValueError("GEMINI_API_KEY introuvable dans .env")


# 2. Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent

CONTEXT_PATH = BASE_DIR / "data" / "agent_context.json"
COMMENTS_PATH = BASE_DIR / "data" / "socialpulse_comments_synthetic.csv"
OUTPUT_PATH = BASE_DIR / "data" / "agent_response.json"


# 3. Load analysis context
with open(CONTEXT_PATH, "r", encoding="utf-8") as file:
    agent_context = json.load(file)


# 4. Load original comments for evidence verification
comments_by_id = {}

with open(COMMENTS_PATH, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    print("CSV columns:", reader.fieldnames)

    for row in reader:
        comments_by_id[row["comment_id"]] = row["comment_text"]


# 5. Initialize Gemini
client = genai.Client()


# 6. Prepare the agent request
user_prompt = f"""
Analyze the following customer feedback data.

Your response must follow this JSON schema:
{json.dumps(AGENT_OUTPUT_SCHEMA, ensure_ascii=False)}

DATA:
{json.dumps(agent_context, ensure_ascii=False)}

Return only a valid JSON object.
"""


# 7. Generate the agent response
print("Generating business insights with Gemini...")

response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=user_prompt,
    config={
        "system_instruction": SYSTEM_PROMPT,
        "response_mime_type": "application/json",
        "temperature": 0.2
    }
)

if not response.text:
    raise ValueError("Gemini returned an empty response.")

print("Gemini response received!")


# 8. Validate the response structure
agent_result = AgentResponse.model_validate_json(response.text)

print("Pydantic validation successful!")


# 9. Validate evidence IDs
validate_evidence_ids(
    agent_result,
    agent_context["metadata"]["available_comment_ids"]
)

print("Evidence IDs validation successful!")


# 10. Validate evidence content
validate_evidence_content(
    agent_result,
    comments_by_id
)

print("Evidence content validation successful!")







print("\n--- OPPORTUNITY EVIDENCE ---")

for opportunity in agent_result.opportunities:
    print(f"\n{opportunity.title}")

    for comment_id in opportunity.supporting_evidence:
        print(comment_id, ":", comments_by_id[comment_id])









# 11. Save the final result
with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(
        agent_result.model_dump(),
        file,
        ensure_ascii=False,
        indent=4
    )

print(f"\nAgent response saved successfully: {OUTPUT_PATH}")
print("\nExecutive Summary:")
print(agent_result.executive_summary)
