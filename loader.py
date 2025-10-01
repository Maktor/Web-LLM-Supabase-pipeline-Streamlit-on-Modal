import os, json
import pandas as pd
from dotenv import load_dotenv
import psycopg
from utils.supabase_client import service_client

load_dotenv()

TABLE = "web_items"

DDL = f"""
CREATE TABLE IF NOT EXISTS {TABLE} (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  summary TEXT,
  source_url TEXT,
  extracted_at TIMESTAMPTZ,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
"""

def create_table_if_needed():
    db_url = os.environ.get("SUPABASE_DB_URL")
    if not db_url:
        print("[loader] SUPABASE_DB_URL not set; skip DDL.")
        return
    with psycopg.connect(db_url, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
    print(f"[loader] Ensured table {TABLE} exists.")

def load_json(path="data/structured.json") -> pd.DataFrame:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return pd.DataFrame(data)

def upsert_dataframe(df: pd.DataFrame):
    sb = service_client()
    # supabase-py v2 upsert:
    payload = df.to_dict(orient="records")
    res = sb.table(TABLE).upsert(payload, on_conflict="id").execute()
    print(f"[loader] Upserted {len(payload)} rows. Status: OK")

def run_loader():
    create_table_if_needed()
    df = load_json()
    upsert_dataframe(df)

if __name__ == "__main__":
    run_loader()
