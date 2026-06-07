import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_RATINGS = 500_000
MAX_MOVIES_FOR_PINECONE = 10_000

def main():
    movies = pd.read_csv(RAW_DIR / "movies.csv")
    ratings = pd.read_csv(RAW_DIR / "ratings.csv")
    tags = pd.read_csv(RAW_DIR / "tags.csv")

    movies["genres"] = movies["genres"].fillna("Unknown")
    movies["title"] = movies["title"].fillna("Unknown Title")

    tags["tag"] = tags["tag"].fillna("")
    tags_grouped = (
        tags.groupby("movieId")["tag"]
        .apply(lambda x: " ".join(x.astype(str).head(30)))
        .reset_index()
        .rename(columns={"tag": "tags_joined"})
    )

    movie_text = movies.merge(tags_grouped, on="movieId", how="left")
    movie_text["tags_joined"] = movie_text["tags_joined"].fillna("")

    movie_text["text_for_embedding"] = (
        "Title: " + movie_text["title"].astype(str) +
        ". Genres: " + movie_text["genres"].astype(str).str.replace("|", ", ", regex=False) +
        ". Tags: " + movie_text["tags_joined"].astype(str)
    )

    movie_text = movie_text[["movieId", "title", "genres", "tags_joined", "text_for_embedding"]]
    movie_text.head(MAX_MOVIES_FOR_PINECONE).to_csv(
        OUT_DIR / "movies_pinecone.csv",
        index=False
    )

    ratings = ratings.head(MAX_RATINGS).copy()
    ratings["rating_datetime"] = pd.to_datetime(ratings["timestamp"], unit="s")
    ratings["rating_date"] = ratings["rating_datetime"].dt.date.astype(str)
    ratings["rating_month"] = ratings["rating_datetime"].dt.strftime("%Y-%m")
    ratings["rating_year"] = ratings["rating_datetime"].dt.year.astype(int)

    ratings = ratings.merge(movies[["movieId", "title", "genres"]], on="movieId", how="left")
    ratings["title"] = ratings["title"].fillna("Unknown Title")
    ratings["genres"] = ratings["genres"].fillna("Unknown")

    ratings_out = ratings[
        [
            "userId",
            "movieId",
            "rating",
            "timestamp",
            "rating_date",
            "rating_month",
            "rating_year",
            "title",
            "genres",
        ]
    ]

    ratings_out.to_csv(OUT_DIR / "ratings_cassandra.csv", index=False)

    summary = (
        ratings_out.groupby(["movieId", "title", "genres"])
        .agg(
            rating_count=("rating", "count"),
            avg_rating=("rating", "mean"),
            min_rating=("rating", "min"),
            max_rating=("rating", "max")
        )
        .reset_index()
    )

    summary["avg_rating"] = summary["avg_rating"].round(3)
    summary.to_csv(OUT_DIR / "movie_rating_summary.csv", index=False)

    print("Preprocessing selesai.")
    print(f"movies_pinecone.csv: {len(movie_text.head(MAX_MOVIES_FOR_PINECONE))} rows")
    print(f"ratings_cassandra.csv: {len(ratings_out)} rows")
    print(f"movie_rating_summary.csv: {len(summary)} rows")

if __name__ == "__main__":
    main()