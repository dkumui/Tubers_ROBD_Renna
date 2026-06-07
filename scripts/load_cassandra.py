import os
import sys
import pandas as pd
from dotenv import load_dotenv
from pathlib import Path
from tqdm import tqdm

# --- PATCH UNTUK PYTHON 3.12+ ---
# Modul ini harus disuntikkan SEBELUM import cassandra agar inisialisasi tidak crash
try:
    import asyncore
except ImportError:
    import pyasyncore
    sys.modules['asyncore'] = pyasyncore
# --------------------------------

from cassandra.cluster import Cluster
from cassandra.query import BatchStatement
from cassandra import ConsistencyLevel
from cassandra.io.asyncioreactor import AsyncioConnection

load_dotenv()

CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "127.0.0.1")
CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", "9042"))
KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "streaming_film")

DATA_DIR = Path("data/processed")

def get_session():
    # Tetap gunakan asyncio sebagai koneksi utama untuk stabilitas di Python modern
    Cluster.connection_class = AsyncioConnection
    
    cluster = Cluster([CASSANDRA_HOST], port=CASSANDRA_PORT)
    session = cluster.connect()
    session.set_keyspace(KEYSPACE)
    return cluster, session

def split_genres(genres_value):
    if pd.isna(genres_value) or genres_value == "":
        return ["Unknown"]
    return str(genres_value).split("|")

def load_ratings(session):
    df = pd.read_csv(DATA_DIR / "ratings_cassandra.csv")

    insert_by_movie = session.prepare("""
        INSERT INTO ratings_by_movie (
            movie_id, rating_month, rating_timestamp, user_id,
            rating, rating_date, title, genres
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """)

    insert_by_month = session.prepare("""
        INSERT INTO ratings_by_month (
            rating_month, movie_id, rating_timestamp, user_id,
            rating, rating_date, title, genres
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """)

    insert_by_genre_month = session.prepare("""
        INSERT INTO ratings_by_genre_month (
            genre, rating_month, movie_id, rating_timestamp,
            user_id, rating, title
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """)

    for row in tqdm(df.itertuples(index=False), total=len(df), desc="Load ratings"):
        movie_id = int(row.movieId)
        user_id = int(row.userId)
        rating = float(row.rating)
        rating_timestamp = int(row.timestamp)
        rating_date = str(row.rating_date)
        rating_month = str(row.rating_month)
        title = str(row.title)
        genres = str(row.genres)

        session.execute(
            insert_by_movie,
            (
                movie_id,
                rating_month,
                rating_timestamp,
                user_id,
                rating,
                rating_date,
                title,
                genres,
            )
        )

        session.execute(
            insert_by_month,
            (
                rating_month,
                movie_id,
                rating_timestamp,
                user_id,
                rating,
                rating_date,
                title,
                genres,
            )
        )

        for genre in split_genres(genres):
            session.execute(
                insert_by_genre_month,
                (
                    genre,
                    rating_month,
                    movie_id,
                    rating_timestamp,
                    user_id,
                    rating,
                    title,
                )
            )

def load_summary(session):
    df = pd.read_csv(DATA_DIR / "movie_rating_summary.csv")

    insert_summary = session.prepare("""
        INSERT INTO movie_rating_summary (
            movie_id, title, genres, rating_count,
            avg_rating, min_rating, max_rating
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """)

    insert_summary_by_count = session.prepare("""
        INSERT INTO movie_rating_summary_by_count (
            bucket, rating_count, movie_id, title, genres, avg_rating
        ) VALUES (?, ?, ?, ?, ?, ?)
    """)

    for row in tqdm(df.itertuples(index=False), total=len(df), desc="Load summary"):
        movie_id = int(row.movieId)
        title = str(row.title)
        genres = str(row.genres)
        rating_count = int(row.rating_count)
        avg_rating = float(row.avg_rating)
        min_rating = float(row.min_rating)
        max_rating = float(row.max_rating)

        session.execute(
            insert_summary,
            (
                movie_id,
                title,
                genres,
                rating_count,
                avg_rating,
                min_rating,
                max_rating,
            )
        )

        session.execute(
            insert_summary_by_count,
            (
                "all",
                rating_count,
                movie_id,
                title,
                genres,
                avg_rating,
            )
        )

def main():
    cluster, session = get_session()
    try:
        load_ratings(session)
        load_summary(session)
        print("Load data Cassandra selesai.")
    finally:
        cluster.shutdown()

if __name__ == "__main__":
    main()