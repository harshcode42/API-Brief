import csv
from pathlib import Path


def export_news_csv(articles: list, summary: str) -> None:

    project_root = Path(__file__).resolve().parents[2]

    output_dir = project_root / "output"
    output_dir.mkdir(exist_ok=True)

    filename = output_dir / "news_brief.csv"

    fieldnames = [
        "title",
        "source",
        "published_at",
        "description",
        "url",
        "ai_summary"
    ]

    with filename.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for article in articles:
            writer.writerow({
                "title": article.get("title"),
                "source": article.get("source", {}).get("name"),
                "published_at": article.get("publishedAt"),
                "description": article.get("description"),
                "url": article.get("url"),
                "ai_summary": summary
            })

    print(f"CSV exported successfully: {filename}")
