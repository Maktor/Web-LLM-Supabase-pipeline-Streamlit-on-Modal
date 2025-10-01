import json, os, datetime, hashlib
from dotenv import load_dotenv
from utils.llm_client import chat_json
from utils.structure_schema import SCHEMA_MARKDOWN

load_dotenv()

def _now_iso():
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"

def build_prompt(page_url: str, raw_text: str) -> str:
    # Keep prompt short; models do better with concise instructions + schema
    head = f"""
From the following web page text, extract a *useful list* of items (articles, sections, headers, or key facts) that a user would want to browse later.

Rules:
- Output ONLY JSON (an array of objects); NO comments or prose.
- Use the schema below.
- If you cannot find a specific item URL, set "source_url" to: {page_url}
- Generate stable ids: e.g., lowercased slug or sha1(title+source_url).
- Set extracted_at to the page's apparent time if present; else now.
- Set updated_at to now.
Schema:
{SCHEMA_MARKDOWN}
"""
    # Trim the raw text to a reasonable chunk to keep costs sane.
    snippet = raw_text[:15000]
    return head + "\n\nTEXT START\n" + snippet + "\nTEXT END"

def ensure_valid_json(text: str):
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            data = [data]
        assert isinstance(data, list)
        # Minimal field sanity
        required = {"id","title","summary","source_url","extracted_at","updated_at"}
        for obj in data:
            if not required.issubset(set(obj.keys())):
                raise ValueError("Missing required keys in one or more objects.")
        return data
    except Exception as e:
        raise ValueError(f"LLM did not return valid JSON: {e}")

def run_structurer(blob_path="data/raw_blob.txt", page_url_env="SCRAPE_URL", out_path="data/structured.json"):
    page_url = os.environ[page_url_env]
    with open(blob_path, "r", encoding="utf-8") as f:
        raw = f.read()

    prompt = build_prompt(page_url, raw)
    raw_json = chat_json(prompt)
    data = ensure_valid_json(raw_json)

    # Optional: normalize ids deterministically
    for obj in data:
        basis = (obj.get("title","") + "|" + obj.get("source_url","")).encode("utf-8")
        obj["id"] = hashlib.sha1(basis).hexdigest()[:16]

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[structurer] Wrote {len(data)} objects to {out_path}")

if __name__ == "__main__":
    run_structurer()
