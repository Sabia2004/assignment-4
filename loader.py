import os
import json
import pandas as pd
from datetime import datetime, timezone
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
TABLE = os.getenv("SUPABASE_TABLE", "documents")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Missing SUPABASE_URL or SUPABASE_KEY in .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Path to JSON data
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "structured.json")

# Load JSON
with open(DATA_FILE, "r") as f:
    data = json.load(f)

# Normalize JSON to DataFrame
df = pd.json_normalize(data)

# Ensure 'updated_at' column exists
if 'updated_at' not in df.columns:
    df['updated_at'] = datetime.now(timezone.utc)

# Iterate over each row and upsert into Supabase
for _, row in df.iterrows():
    record = {
        "id": row.get("id"),
        "title": row.get("title"),
        "section": row.get("section"),
        "summary": row.get("summary"),
        "key_points": json.loads(row["key_points"]) if isinstance(row.get("key_points"), str) else row.get("key_points"),
        "source_url": row.get("source_url"),
        "extracted_at": row.get("extracted_at"),
        "updated_at": row.get("updated_at").isoformat() if isinstance(row.get("updated_at"), datetime) else row.get("updated_at")
    }

    try:
        response = supabase.table(TABLE).upsert(record).execute()
        if getattr(response, "status_code", None) in (200, 201, 204):
            print(f"✅ Upsert successful for id={record['id']}")
        else:
            print(f"❌ Upsert failed for id={record['id']}: {response}")
    except Exception as e:
        print(f"❌ Upsert error for id={record['id']}: {e}")
