"""
  Steam Games Data Pipeline
  "Information is the oil of the 21st Century, and analytics
   is the combustion engine" - WEF
"""
import pandas as pd
from pathlib import Path
import logger
import datetime

#Config
DATA      = Path("data/games_raw.csv")
OUT_DATA  = Path("data/games_clean.csv")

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

#EXTRACT
def extract(path: Path) -> pd.DataFrame:
    """
    Read the raw Steam games CSV from disk.
    Everything is loaded as strings first to avoid
    pandas making assumptions about data types.
    """
    logger.log(f"[EXTRACT] Starting extraction from: {path}")

    if not path.exists():
        logger.log(f"[EXTRACT] ERROR - File not found: {path}")
        raise FileNotFoundError(f"Could not find data file: {path}")

    df = pd.read_csv(path, dtype=str)

    logger.log(f"[EXTRACT] Success - Loaded {len(df):,} rows and {len(df.columns)} columns")
    return df

#TRANSFORM
def drop_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Drop columns we don't need.
    We only keep columns relevant to our analysis.
    """
    logger.log(f"[TRANSFORM] Dropping unnecessary columns")
    logger.log(f"[TRANSFORM] Keeping {len(KEEP_COLS)} of {len(df.columns)} columns: {KEEP_COLS}")

    df = df[KEEP_COLS].copy()

    logger.log(f"[TRANSFORM] Column drop complete")
    return df


def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows based on appid.
    Each game should only appear once in the dataset. (STILL NEEDS WORK!!)
    """
    logger.log(f"[TRANSFORM] Checking for duplicate appids")

    before = len(df)
    df = df.drop_duplicates(subset=["appid"]).copy()
    dropped = before - len(df)

    if dropped > 0:
        logger.log(f"[TRANSFORM] Removed {dropped:,} duplicate rows")
    else:
        logger.log(f"[TRANSFORM] No duplicates found")

    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and cast the data:
    """
    logger.log(f"[TRANSFORM] Starting data cleaning")

    #Cast numeric columns
    logger.log(f"[TRANSFORM] Casting {len(NUMERIC_COLS)} columns to numeric: {NUMERIC_COLS}")
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    #Strip whitespace
    logger.log(f"[TRANSFORM] Stripping whitespace from string columns")
    str_cols = df.select_dtypes(include="str").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    #Drop rows missing critical fields
    logger.log(f"[TRANSFORM] Dropping rows with missing values in critical columns: {CRITICAL_COLS}")
    before = len(df)
    df = df.dropna(subset=CRITICAL_COLS).copy()
    dropped = before - len(df)

    if dropped > 0:
        logger.log(f"[TRANSFORM] Dropped {dropped:,} rows with missing critical fields")
    else:
        logger.log(f"[TRANSFORM] No rows dropped - all critical fields present")

    logger.log(f"[TRANSFORM] Clean complete - Final shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df



#LOAD
def load(df: pd.DataFrame, out_path: Path) -> None:
    """
    Save the cleaned DataFrame to a CSV file.
    This will be the input for our SQL warehouse next.
    """
    logger.log(f"[LOAD] Saving cleaned data to: {out_path}")

    out_path.parent.mkdir(exist_ok=True)
    df.to_csv(out_path, index=False)

    logger.log(f"[LOAD] Success - Wrote {len(df):,} rows to {out_path}")



#Main
def main():
    logger.log("=" * 55)
    logger.log("  Steam Games ETL Pipeline Starting")
    logger.log("=" * 55)
    pipeline_start = datetime.datetime.now()

    #Extract
    t = datetime.datetime.now()
    raw = extract(DATA)
    logger.timer("Extract", t)

    #Transform
    t = datetime.datetime.now()
    df = drop_columns(raw)
    logger.timer("Drop columns", t)

    t = datetime.datetime.now()
    df = drop_duplicates(df)
    logger.timer("Drop duplicates", t)

    t = datetime.datetime.now()
    df = clean(df)
    logger.timer("Clean", t)

    #Load
    t = datetime.datetime.now()
    load(df, OUT_DATA)
    logger.timer("Load", t)

    logger.log("=" * 55)
    logger.timer("Total pipeline", pipeline_start)
    logger.log("=" * 55)


if __name__ == "__main__":
    main()