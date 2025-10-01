import os, time
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup

load_dotenv()
TARGET = os.environ["SCRAPE_URL"]

def extract_main_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script","style","noscript"]):
        tag.decompose()
    candidates = []
    for sel in ["article", "main", "div#content", "div.post", "div.article", "section", "body"]:
        el = soup.select_one(sel)
        if el:
            candidates.append(el.get_text(separator="\n", strip=True))
    text = max(candidates, key=len) if candidates else soup.get_text(separator="\n", strip=True)
    return text

def run_collector(save_path="data/raw_blob.txt"):
    os.makedirs("data", exist_ok=True)
    r = requests.get(TARGET, timeout=30)
    r.raise_for_status()
    blob = extract_main_text(r.text)
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(blob)
    print(f"[collector] Saved {len(blob)} chars to {save_path}")

if __name__ == "__main__":
    run_collector()
