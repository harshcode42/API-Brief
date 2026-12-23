# API-Brief

**An AI-powered News Aggregation and Summarization Tool**

API-Brief is a Python-based CLI application that fetches the latest news articles on a user-provided topic, filters irrelevant articles using AI, generates concise summaries, and exports the results to CSV files.

## Features

- Fetches the latest news using NewsAPI.
- AI-powered article relevance filtering.
- Supports different topics and related keywords.
- Generates AI-powered news summaries using Google Gemini.
- Exports relevant articles and summaries to CSV.
- Configurable API keys using environment variables.
- Logging and error handling.

## Tech Stack

- Python
- NewsAPI
- Google Gemini API
- Requests
- Pandas
- Python Dotenv

## Project Structure

```text
API-Brief/
│
├── src/
│   └── api_brief/
│       ├── __init__.py
│       ├── main.py
│       ├── api_client.py
│       ├── summarizer.py
│       └── exporter.py
│
├── exports/
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/harshcode42/API-Brief.git
cd API-Brief
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows Git Bash:**

```bash
source .venv/Scripts/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

Create a `.env` file in the project root:

```env
NEWS_API_KEY=your_newsapi_key
GEMINI_API_KEY=your_gemini_api_key
```

Never commit your `.env` file or expose API keys publicly.

### 5. Run the application

```bash
python -m api_brief.main
```

Enter your preferred news topic when prompted.

## How It Works

1. User enters a news topic.
2. Application fetches news articles from NewsAPI.
3. AI evaluates article relevance.
4. Irrelevant articles are filtered out.
5. Google Gemini generates an overall news summary.
6. Relevant articles and the summary are exported to CSV.

## Future Improvements

- Semantic relevance scoring (0–100).
- Duplicate article detection.
- Relevance reason and category columns.
- Improved filtering of indirectly related articles.
- Additional export formats.
- Improved news categorization.

## Author

**Harshwardhan Suryavanshi**

## Repository

**https://github.com/harshcode42/API-Brief**

## License

This project is available for educational and personal use.
