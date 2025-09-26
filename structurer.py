import os
import json
import uuid
from datetime import datetime
from openai import OpenAI

# Load OpenAI client
endpoint = "https://cdong1--azure-proxy-web-app.modal.run"
api_key = "supersecretkey"
deployment_name = "gpt-4o"

client = OpenAI(base_url=endpoint, api_key=api_key)

# Load blob
with open("data/raw_blob.txt", "r", encoding="utf-8") as f:
    blob = f.read()

# Build prompt
prompt = f"""
You are a JSON API. Extract structured info from this text. 
Return a JSON array of objects with fields:
- id (unique string)
- title (section or document title)
- section (optional subsection)
- summary (summary of this section)
- key_points (list of important points)
- source_file (PDF file name)
- extracted_at (ISO timestamp)

Do NOT include any text outside JSON.

Text:
{blob[:4000]}
"""

# Call LLM
response = client.chat.completions.create(
    model=deployment_name,
    messages=[{"role": "user", "content": prompt}],
)

raw_output = response.choices[0].message.content

# Save raw LLM output
os.makedirs("data", exist_ok=True)
with open("data/llm_raw_output.txt", "w", encoding="utf-8") as f:
    f.write(raw_output)

# Try parsing JSON
try:
    data = json.loads(raw_output)
except json.JSONDecodeError:
    print("⚠️ LLM output not valid JSON. Check data/llm_raw_output.txt")
    data = []

# Add id/extracted_at if missing
for r in data:
    if "id" not in r or not r["id"]:
        r["id"] = str(uuid.uuid4())
    if "extracted_at" not in r or not r["extracted_at"]:
        r["extracted_at"] = datetime.utcnow().isoformat() + "Z"
    if "source_file" not in r:
        r["source_file"] = "Skin Care Routine.pdf"

# Save structured JSON
with open("data/structured.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("✅ Wrote data/structured.json")
