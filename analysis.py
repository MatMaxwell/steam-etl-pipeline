"""
analysis.py
Steam Games Data Pipeline
"Information is the oil of the 21st Century, and analytics
 is the combustion engine" - WEF
"""
import pandas as pd
import matplotlib.pyplot as plt
 
#load the clean data
df = pd.read_csv("data/games_clean.csv")
print(f"loaded {len(df)} rows")
 
 
#top 10 most positively reviewed games
top_positive = df.sort_values("positive", ascending=False).head(10)
 
plt.figure(figsize=(10, 6))
plt.barh(top_positive["name"], top_positive["positive"])
plt.xlabel("Positive Reviews")
plt.title("Top 10 Most Positively Reviewed Games")
plt.tight_layout()
plt.savefig("data/charts/top_positive.png")
plt.close()
print("saved top_positive.png")
 
 
#best positive to negative ratio 
df["total_reviews"] = df["positive"] + df["negative"]
df["ratio"] = df["positive"] / df["total_reviews"]
#get rid of games that have no reviews
qualified = df[df["total_reviews"] >= 1000]
best = qualified.sort_values("ratio", ascending=False).head(10)
 
plt.figure(figsize=(10, 6))
plt.barh(best["name"], best["ratio"] * 100)
plt.xlabel("Positive Rate (%)")
plt.title("Top 10 Games by Positive Review Ratio")
plt.tight_layout()
plt.savefig("data/charts/best_ratio.png")
plt.close()
print("saved best_ratio.png")
 
 
#3best metacritic scores
scored = df[df["metacritic_score"] > 0]
top_meta = scored.sort_values("metacritic_score", ascending=False).head(10)
 
plt.figure(figsize=(10, 6))
plt.barh(top_meta["name"], top_meta["metacritic_score"])
plt.xlabel("Metacritic Score")
plt.title("Top 10 Metacritic Scores")
plt.tight_layout()
plt.savefig("data/charts/top_metacritic.png")
plt.close()
print("saved top_metacritic.png")
 
 
#4most common genres
all_genres = df["genres"].dropna().str.split(",").explode().str.strip()
genre_counts = all_genres.value_counts().head(10)
 
plt.figure(figsize=(10, 6))
genre_counts.plot(kind="bar")
plt.xlabel("Genre")
plt.ylabel("Number of Games")
plt.title("Most Common Genres")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("data/charts/popular_genres.png")
plt.close()
print("saved popular_genres.png")
 
 
#5most played by average playtime
#playtime is in minutes so convert to hours
df["hours"] = df["average_playtime_forever"] / 60
#skip games with non-ascii names so matplotlib doesnt choke on CJK characters
ascii_only = df[df["name"].str.isascii().fillna(False)]
top_played = ascii_only.sort_values("hours", ascending=False).head(10)
 
plt.figure(figsize=(10, 6))
plt.barh(top_played["name"], top_played["hours"])
plt.xlabel("Average Playtime (hours)")
plt.title("Top 10 Most Played Games")
plt.tight_layout()
plt.savefig("data/charts/most_played.png")
plt.close()
print("saved most_played.png")
 
 
#6price distribution, cutting anything over $60 so outliers dont ruin the chart
prices = df[(df["price"] > 0) & (df["price"] <= 60)]["price"]
 
plt.figure(figsize=(10, 6))
plt.hist(prices, bins=40)
plt.xlabel("Price (USD)")
plt.ylabel("Number of Games")
plt.title("Game Price Distribution")
plt.tight_layout()
plt.savefig("data/charts/price_distribution.png")
plt.close()
print("saved price_distribution.png")
 
 
print("done")