"""
upload_to_s3.py
Steam Games Data Pipeline
"Information is the oil of the 21st Century, and analytics
 is the combustion engine" - WEF
"""
import boto3
import os
from pathlib import Path
from dotenv import load_dotenv
import logger

load_dotenv()

BUCKET = os.getenv("S3_BUCKET")
S3_KEY = os.getenv("S3_KEY", "steam_games.db")


def upload(db: Path) -> None:
    size_mb = db.stat().st_size / (1024 * 1024)
    logger.log(f"[S3] Uploading {db} ({size_mb:.1f} MB) to s3://{BUCKET}/{S3_KEY}")
    boto3.client("s3").upload_file(str(db), BUCKET, S3_KEY)
    logger.log(f"[S3] Upload complete")