"""
main.py
Steam Games Data Pipeline
"Information is the oil of the 21st Century, and analytics
 is the combustion engine" - WEF
RUN THIS!!!
"""
import pandas as pd
from pathlib import Path
import logger
import datetime
import subprocess
from dotenv import load_dotenv
import os
import analysis
import upload_to_s3

load_dotenv()

#Config
DATA     = Path("data/games_raw.csv")
OUT_DATA = Path("data/games_clean.csv")
DB       = Path("data/steam_games.db")
SCHEMA   = Path("load.sql")
BUCKET   = os.getenv("S3_BUCKET")
S3_KEY   = os.getenv("S3_KEY", "steam_games.db")

KEEP_COLS = [
    "appid", "name", "release_date", "price", "required_age",
    "developers", "publishers", "genres", "categories",
    "positive", "negative", "estimated_owners",
    "average_playtime_forever", "peak_ccu", "metacritic_score"
]

NUMERIC_COLS = [
    "price", "required_age", "positive", "negative",
    "average_playtime_forever", "peak_ccu", "metacritic_score"
]

CRITICAL_COLS = ["appid", "name", "price"]

LIST_COLS = ["genres", "categories", "developers", "publishers"]


#Extract
def extract(path: Path) -> pd.DataFrame:
    logger.log(f"[EXTRACT] Starting extraction from: {path}")

    if not path.exists():
        logger.log(f"[EXTRACT] ERROR - File not found: {path}")
        raise FileNotFoundError(f"Could not find data file: {path}")

    df = pd.read_csv(path, dtype=str)
    logger.log(f"[EXTRACT] Loaded {len(df):,} rows and {len(df.columns)} columns")
    return df


#Transform
def drop_columns(df: pd.DataFrame) -> pd.DataFrame:
    logger.log(f"[TRANSFORM] Keeping {len(KEEP_COLS)} of {len(df.columns)} columns")
    return df[KEEP_COLS].copy()


def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates(subset=["appid"]).copy()
    df = df.drop_duplicates(subset=["name"]).copy()
    dropped = before - len(df)

    if dropped > 0:
        logger.log(f"[TRANSFORM] Removed {dropped:,} duplicate appids")
    else:
        logger.log(f"[TRANSFORM] No duplicates found")

    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    logger.log(f"[TRANSFORM] Casting numeric columns")
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    logger.log(f"[TRANSFORM] Stripping whitespace")
    for col in df.select_dtypes(include="str").columns:
        df[col] = df[col].str.strip()

    logger.log(f"[TRANSFORM] Cleaning list columns")
    for col in LIST_COLS:
        df[col] = df[col].str.replace(r"[\[\]']", "", regex=True).str.strip()

    before = len(df)
    df = df.dropna(subset=CRITICAL_COLS).copy()
    dropped = before - len(df)

    if dropped > 0:
        logger.log(f"[TRANSFORM] Dropped {dropped:,} rows missing critical fields")

    logger.log(f"[TRANSFORM] Done - {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df


#Load
def load(df: pd.DataFrame, out_path: Path) -> None:
    out_path.parent.mkdir(exist_ok=True)
    df.to_csv(out_path, index=False)
    logger.log(f"[LOAD] Wrote {len(df):,} rows to {out_path}")


#Star Schema
def build_star_schema() -> None:
    logger.log(f"[SCHEMA] Building star schema from {SCHEMA}")
    subprocess.run(
        ["sqlite3", str(DB), "-init", str(SCHEMA), ""],
        check=True, capture_output=True
    )
    logger.log(f"[SCHEMA] Database built at {DB}")


#Main
def main():
    pipeline_start = datetime.datetime.now()
    #load raw csv
    t = datetime.datetime.now()
    raw = extract(DATA)
    logger.timer("Extract", t)
    #drop unused columns
    t = datetime.datetime.now()
    df = drop_columns(raw)
    logger.timer("Drop columns", t)
    #remove duplicate games
    t = datetime.datetime.now()
    df = drop_duplicates(df)
    logger.timer("Drop duplicates", t)
    #cast types, strip whitespace, drop bad rows
    t = datetime.datetime.now()
    df = clean(df)
    logger.timer("Clean", t)
    #write clean csv
    t = datetime.datetime.now()
    load(df, OUT_DATA)
    logger.timer("Load", t)
    #generate charts
    t = datetime.datetime.now()
    analysis.analyze(df)
    logger.timer("Analyze", t)
    #build flat + star schema db
    t = datetime.datetime.now()
    build_star_schema()
    logger.timer("Build star schema", t)
    #upload db to s3
    t = datetime.datetime.now()
    upload_to_s3.upload(DB)
    logger.timer("Upload to S3", t)
    logger.timer("Total pipeline", pipeline_start)
    
 
if __name__ == "__main__":
    main()