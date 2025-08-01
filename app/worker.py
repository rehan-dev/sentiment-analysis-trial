import os
import uuid
from celery import Celery
import csv
import io

from pathlib import Path

from fastapi.responses import FileResponse

from .service import sentiment_analysis

celery_app = Celery(
    "worker",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0"
)

@celery_app.task
def process_csv_file(content: str, file_name):
    input_io = io.StringIO(content)

    reader = csv.DictReader(input_io)

    if reader.fieldnames is None:
        return {"error":"CSV file is missing headers."}

    fieldnames = reader.fieldnames

    updated_rows = []
    percentages = []

    sentiment_counts = {"Positive": 0, "Negative": 0, "Neutral": 0}
    sentiment_sums = {"Positive": 0.0, "Negative": 0.0, "Neutral": 0.0}
    for row in reader:
        sentiment, score = sentiment_analysis(row["comment"])
        row["analysis"] = sentiment
        updated_rows.append(row)

        sentiment_counts[sentiment] += 1
        sentiment_sums[sentiment] += score

    
    total_comments = sum(sentiment_counts.values())
    percentages = {k: round((v / total_comments) * 100, 2) for k, v in sentiment_counts.items()}

    
        
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    task_id = str(uuid.uuid4())
    output_file = output_dir / f"{file_name}_{task_id}.csv"
    with open(output_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(updated_rows)

    return {
            "file_path": str(output_file),
            "counts": sentiment_counts,
            "percentages": percentages 
            }
