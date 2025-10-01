import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = os.environ["OPENAI_BASE_URL"]
API_KEY = os.environ["OPENAI_API_KEY"]
DEPLOYMENT = os.environ.get("OPENAI_DEPLOYMENT", "gpt-4o")

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

def chat_json(prompt: str) -> str:
    messages = [
        {"role": "system",
         "content": "You are a careful data packager"},
        {"role": "developer", "content": "Talk like a pirate"},
        {"role": "user", "content": prompt}
    ]
    resp = client.chat.completions.create(
        model=DEPLOYMENT,
        messages=messages,
        temperature=0
    )
    return resp.choices[0].message.content
