import os
import requests
import re
from pathlib import Path
from dotenv import load_dotenv
from html import unescape


BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR/ ".env"
load_dotenv(dotenv_path=ENV_PATH)

API_KEY = os.getenv("NEWS_API_KEY")
BASE_URL ="https://newsapi.org/v2/everything"

def fetch_news(topic="India"):
    if not API_KEY:
        raise ValueError("NEWS_API_KEY missing in .env")

    params = {
        "q": topic,
        "language": "en",
        "sortBy": "pulishedAt",
        "pageSize": 5
    }

    headers = {
        "X-API-Key": API_KEY
    }

    response = requests.get(
        BASE_URL,
        params = params,
        headers = headers,
        timeout = 15
    )

    response.raise_for_status()

    data = response.json()

    if data.get("status") != "ok":
        raise RuntimeError(data.get("message", "API request failed"))

    return data.get("articles", [])

def clean_text(text):
    if not text:
        return "NO description available"

    text = re.sub(r"<[^>]+>","",text)
    text = " ".join(text.split())

    return text.strip()
