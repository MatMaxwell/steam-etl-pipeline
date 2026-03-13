import sqlite3
import pandas as pd
from pathlib import Path
import logger
import datetime

CLEAN_DATA = Path("data/games_clean.csv")
DB_PATH    = Path("data/steam_games.db")
TABLE_NAME = "games"
 
 
#Load
def load_to_db(csv_path: Path, db_path: Path) -> None:
    """
    Read the cleaned CSV and insert all rows into a SQLite database.
    If the table already exists, we replace it so every run is fresh.
    """
    logger.log(f"[DB] Reading cleaned data from: {csv_path}")
    df = pd.read_csv(csv_path)
    logger.log(f"[DB] Loaded {len(df):,} rows to insert into database")
 
    logger.log(f"[DB] Connecting to SQLite database at: {db_path}")
    conn = sqlite3.connect(db_path)
 
    logger.log(f"[DB] Writing to table: '{TABLE_NAME}' (replace if exists)")
    df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)
 
    logger.log(f"[DB] Success - {len(df):,} rows written to '{TABLE_NAME}'")
    conn.close()
 
 
#Query
def query_game(db_path: Path, search_term: str) -> pd.DataFrame:
    """
    Search for a game by name using a LIKE query.
    Returns all matching rows as a DataFrame.
    """
    logger.log(f"[QUERY] Searching for: '{search_term}'")
 
    conn = sqlite3.connect(db_path)
 
    sql = f"""
        SELECT
            appid,
            name,
            release_date,
            price,
            genres,
            positive,
            negative,
            estimated_owners,
            average_playtime_forever,
            metacritic_score
        FROM {TABLE_NAME}
        WHERE name LIKE ?
    """
 
    df = pd.read_sql_query(sql, conn, params=(f"%{search_term}%",))
    conn.close()
 
    logger.log(f"[QUERY] Found {len(df)} result(s) for '{search_term}'")
    return df
 
 
#MAIN
def main():
    logger.log("=" * 55)
    logger.log("  Steam Games Database Loader Starting")
    logger.log("=" * 55)
 
    #SLoad into DB
    t = datetime.datetime.now()
    load_to_db(CLEAN_DATA, DB_PATH)
    logger.timer("Load to database", t)
 
    #TEST QEUERY FOR CS2
    t = datetime.datetime.now()
    results = query_game(DB_PATH, "Counter-Strike 2")
    logger.timer("Query", t)
 
    #Print results
    if results.empty:
        logger.log("[QUERY] No results found")
    else:
        print("\n" + "=" * 55)
        print("  Query Results: Counter-Strike 2")
        print("=" * 55)
        for _, row in results.iterrows():
            print(f"  App ID         : {row['appid']}")
            print(f"  Name           : {row['name']}")
            print(f"  Release Date   : {row['release_date']}")
            print(f"  Price          : ${row['price']}")
            print(f"  Genres         : {row['genres']}")
            print(f"  Positive       : {int(row['positive']):,}")
            print(f"  Negative       : {int(row['negative']):,}")
            print(f"  Estimated Owner: {row['estimated_owners']}")
            print(f"  Avg Playtime   : {row['average_playtime_forever']} mins")
            print(f"  Metacritic     : {row['metacritic_score']}")
        print("=" * 55)
 
    logger.log("=" * 55)
    logger.log("  Database load complete")
    logger.log("=" * 55)
 
 
if __name__ == "__main__":
    main()
 