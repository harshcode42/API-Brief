
import os
import csv
import json
import logging
from pathlib import Path
from datetime import datetime

import requests
from dotenv import load_dotenv
from google import genai


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

ENV_PATH = BASE_DIR / ".env"

EXPORT_DIR = BASE_DIR / "exports"

EXPORT_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(ENV_PATH)

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

NEWS_URL = "https://newsapi.org/v2/everything"

GEMINI_MODEL = "gemini-3.5-flash-lite"


# ==========================================
# LOGGING
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# GEMINI CLIENT
# ==========================================

client = None

if GEMINI_API_KEY:
    client = genai.Client(
        api_key=GEMINI_API_KEY
    )


# ==========================================
# FETCH NEWS
# ==========================================

def fetch_news(topic: str) -> list:

    logger.info("Fetching news for topic: %s", topic)

    params = {
        "q": topic,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 10,
        "apiKey": NEWS_API_KEY
    }

    try:

        response = requests.get(
            NEWS_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        if data.get("status") != "ok":

            raise ValueError(
                data.get("message", "News API request failed")
            )

        articles = data.get("articles", [])

        if not articles:

            logger.warning("No articles found.")

            return []

        logger.info(
            "%d articles fetched.",
            len(articles)
        )

        return articles

    except requests.exceptions.RequestException as error:

        logger.error("News API error: %s", error)

        raise


# ==========================================
# PREPARE ARTICLE DATA
# ==========================================

def prepare_articles(articles: list) -> list:

    prepared = []

    for article in articles:

        source = article.get("source") or {}

        prepared.append({

            "Title": article.get("title") or "",

            "Source": source.get("name") or "",

            "Author": article.get("author") or "",

            "Published_At": article.get("publishedAt") or "",

            "Description": article.get("description") or "",

            "URL": article.get("url") or ""

        })

    return prepared


# ==========================================
# AI RELEVANCE FILTER + SUMMARY
# ==========================================

def analyze_news(topic: str, articles: list) -> tuple:

    logger.info(
        "Analyzing article relevance using AI..."
    )

    prepared = prepare_articles(articles)

    article_text = json.dumps(
        prepared,
        ensure_ascii=False
    )

    prompt = f"""
You are a professional news research analyst.

USER'S NEWS TOPIC:
{topic}

ARTICLES:
{article_text}

YOUR TASK:

Analyze every article semantically.

IMPORTANT RELEVANCE RULES:

1. Understand the actual meaning and context
   of the user's topic.

2. Do not depend only on exact keyword matches.

3. Understand related concepts, technologies,
   industries, applications, events and developments.

4. Recognize different terminology and expressions
   describing the same underlying subject.

5. Include an article when its main subject is
   genuinely relevant to the user's topic.

6. Exclude articles that only mention a related
   word incidentally.

7. Exclude unrelated stock market news,
   advertisements, opinions without relevant
   substance and unrelated developments.

8. Do not force unrelated articles into the results.

9. Preserve the original article information.

10. Do not invent facts.

OUTPUT:

Return ONLY valid JSON in this exact structure:

{{
    "relevant_indices": [0, 2],
    "summary": "A concise summary of the relevant articles."
}}

The indices must refer to the original article
positions, starting from zero.

If no articles are relevant, return:

{{
    "relevant_indices": [],
    "summary": "No relevant articles were found."
}}

The summary should identify the main developments,
common themes and important differences.

Use only the supplied article information.
"""

    try:

        response = client.models.generate_content(

            model=GEMINI_MODEL,

            contents=prompt,

            config={
                "response_mime_type": "application/json"
            }

        )

        result = json.loads(response.text)

        indices = result.get("relevant_indices", [])

        summary = result.get(
            "summary",
            "No summary available."
        )

        # Validate indices

        valid_indices = []

        for index in indices:

            if (
                isinstance(index, int)
                and 0 <= index < len(articles)
                and index not in valid_indices
            ):

                valid_indices.append(index)

        relevant_articles = [
            articles[index]
            for index in valid_indices
        ]

        logger.info(
            "%d relevant articles found out of %d.",
            len(relevant_articles),
            len(articles)
        )

        logger.info("AI analysis completed successfully.")

        return relevant_articles, summary

    except Exception as error:

        logger.error(
            "AI analysis error: %s",
            error
        )

        raise


# ==========================================
# EXPORT CSV
# ==========================================

def export_csv(
    topic: str,
    articles: list,
    summary: str
) -> Path:

    logger.info("Exporting CSV...")

    try:

        # Automatically create exports folder

        EXPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = f"news_brief_{timestamp}.csv"

        filepath = EXPORT_DIR / filename

        fieldnames = [

            "Topic",
            "Title",
            "Source",
            "Author",
            "Published_At",
            "Description",
            "URL"

        ]

        with open(
            filepath,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            # Write relevant articles

            for article in articles:

                source = article.get("source") or {}

                writer.writerow({

                    "Topic": topic,

                    "Title": article.get("title") or "",

                    "Source": source.get("name") or "",

                    "Author": article.get("author") or "",

                    "Published_At": article.get("publishedAt") or "",

                    "Description": article.get("description") or "",

                    "URL": article.get("url") or ""

                })

            # Write AI summary

            writer.writerow({

                "Topic": "Overall Summary",

                "Title": summary,

                "Source": "",

                "Author": "",

                "Published_At": "",

                "Description": "",

                "URL": ""

            })

        logger.info(
            "CSV exported successfully: %s",
            filepath
        )

        return filepath

    except OSError as error:

        logger.error(
            "CSV export error: %s",
            error
        )

        raise


# ==========================================
# DISPLAY ARTICLES
# ==========================================

def display_articles(articles: list):

    print("\n========== RELEVANT ARTICLES ==========\n")

    if not articles:

        print("No relevant articles found.")

        return

    for index, article in enumerate(articles, 1):

        source = article.get("source") or {}

        print(f"{index}. {article.get('title', 'No title')}")

        print(
            f"Source: {source.get('name', 'Unknown')}"
        )

        print(
            f"Published: {article.get('publishedAt', 'Unknown')}"
        )

        print(
            f"URL: {article.get('url', '')}"
        )

        print("-" * 65)


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    print("\n======= API BRIEF CLI =======")

    # Check API configuration

    if not NEWS_API_KEY:

        print("Configuration Error: NEWS_API_KEY missing in .env")

        return

    if not GEMINI_API_KEY:

        print("Configuration Error: GEMINI_API_KEY missing in .env")

        return

    try:

        topic = input(
            "Enter news topic: "
        ).strip()

        if not topic:

            print("Error: Topic cannot be empty.")

            return

        # Fetch news

        print("\nFetching news...")

        articles = fetch_news(topic)

        print(
            f"{len(articles)} articles fetched."
        )

        if not articles:

            print("No articles available.")

            return

        # AI analysis

        print(
            "\nFiltering irrelevant articles and generating AI summary..."
        )

        relevant_articles, summary = analyze_news(
            topic,
            articles
        )

        print(
            f"\n{len(relevant_articles)} relevant articles found."
        )

        # Display relevant articles

        display_articles(relevant_articles)

        # Display summary

        print("\n========== AI SUMMARY ==========\n")

        print(summary)

        # Export CSV

        print("\nExporting CSV...")

        filepath = export_csv(
            topic,
            relevant_articles,
            summary
        )

        print("\nCSV exported successfully!")

        print(
            f"File location: {filepath}"
        )

        print("\nHave a good day!")

    except KeyboardInterrupt:

        print("\nApplication cancelled by user.")

    except Exception as error:

        logger.exception(
            "Application error"
        )

        print(f"\nError: {error}")


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":

    main()
