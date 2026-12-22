import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


def summarize_news(articles: list) -> str:

    if not API_KEY:
        raise ValueError("GEMINI_API_KEY missing in .env")

    if not articles:
        raise ValueError("No articles available to summarize")

    news_text = ""

    for index, article in enumerate(articles, start=1):
        news_text += (
            f"\nNews {index}\n"
            f"Title: {article.get('title')}\n"
            f"Description: {article.get('description')}\n"
            f"Source: {article.get('source', {}).get('name')}\n"
        )

    prompt = f"""
    Summarize these news articles.

    Give:
    1. Overall summary
    2. Three important points
    3. Main topic

    Use simple English.
    Do not invent facts.

    News Articles:
    {news_text}
    """

    client = genai.Client(api_key=API_KEY)

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("AI returned an empty summary")

    return response.text
