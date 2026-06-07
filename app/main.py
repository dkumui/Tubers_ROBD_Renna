import os
import time
from functools import lru_cache
from typing import Optional, List, Dict, Any

from dotenv import load_dotenv
from fastapi import FastAPI, Query
from cassandra.cluster import Cluster
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv()

app = FastAPI(
    title="Multimodal Streaming Film Query Aggregator",
    description="Query aggregator untuk Pinecone dan Apache Cassandra",
    version="1.0.0"
)

CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "127.0.0.1")
CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", "9042"))
CASSANDRA_KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "streaming_film")

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "movie-semantic-index")

cluster = Cluster([CASSANDRA_HOST], port=CASSANDRA_PORT)
session = cluster.connect(CASSANDRA_KEYSPACE)

pc = Pinecone(api_key=PINECONE_API_KEY)
pinecone_index = pc.Index(PINECONE_INDEX_NAME)

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


@app.get("/")
def root():
    return {
        "message": "Query Aggregator aktif",
        "db_1": "Pinecone Vector Database",
        "db_2": "Apache Cassandra",
        "domain": "Streaming Film"
    }


@app.get("/query/cassandra/top-rated")
def query_cassandra_top_rated(limit: int = Query(default=10, ge=1, le=100)):
    start = time.perf_counter()

    query = """
        SELECT bucket, rating_count, movie_id, title, genres, avg_rating
        FROM movie_rating_summary_by_count
        WHERE bucket = 'all'
        LIMIT %s
    """

    rows = session.execute(query, [limit])

    data = [
        {
            "movie_id": row.movie_id,
            "title": row.title,
            "genres": row.genres,
            "rating_count": row.rating_count,
            "avg_rating": row.avg_rating
        }
        for row in rows
    ]

    elapsed = round((time.perf_counter() - start) * 1000, 3)

    return {
        "source": "cassandra",
        "query_type": "top_movies_by_rating_count",
        "execution_time_ms": elapsed,
        "count": len(data),
        "data": data
    }


@app.get("/query/cassandra/month")
def query_cassandra_by_month(
    rating_month: str = Query(default="2000-11"),
    limit: int = Query(default=10, ge=1, le=100)
):
    start = time.perf_counter()

    query = """
        SELECT rating_month, movie_id, rating_timestamp, user_id, rating, rating_date, title, genres
        FROM ratings_by_month
        WHERE rating_month = %s
        LIMIT %s
    """

    rows = session.execute(query, [rating_month, limit])

    data = [
        {
            "rating_month": row.rating_month,
            "movie_id": row.movie_id,
            "user_id": row.user_id,
            "rating": row.rating,
            "rating_date": row.rating_date,
            "title": row.title,
            "genres": row.genres
        }
        for row in rows
    ]

    elapsed = round((time.perf_counter() - start) * 1000, 3)

    return {
        "source": "cassandra",
        "query_type": "ratings_by_month",
        "execution_time_ms": elapsed,
        "count": len(data),
        "data": data
    }


@app.get("/query/pinecone/search")
def query_pinecone_search(
    q: str = Query(default="space adventure science fiction"),
    top_k: int = Query(default=5, ge=1, le=50),
    genre: Optional[str] = None
):
    start = time.perf_counter()

    vector = embedding_model.encode(q).tolist()

    pinecone_filter = None
    if genre:
        pinecone_filter = {
            "genres": {"$eq": genre}
        }

    result = pinecone_index.query(
        vector=vector,
        top_k=top_k,
        include_metadata=True,
        filter=pinecone_filter
    )

    data = []

    for match in result.get("matches", []):
        metadata = match.get("metadata", {})
        data.append({
            "movie_id": metadata.get("movie_id"),
            "title": metadata.get("title"),
            "genres": metadata.get("genres"),
            "score": match.get("score"),
            "text": metadata.get("text")
        })

    elapsed = round((time.perf_counter() - start) * 1000, 3)

    return {
        "source": "pinecone",
        "query_type": "semantic_movie_search",
        "query": q,
        "execution_time_ms": elapsed,
        "count": len(data),
        "data": data
    }


@lru_cache(maxsize=1000)
def get_movie_summary(movie_id: int):
    query = """
        SELECT movie_id, title, genres, rating_count, avg_rating, min_rating, max_rating
        FROM movie_rating_summary
        WHERE movie_id = %s
    """

    row = session.execute(query, [movie_id]).one()

    if row is None:
        return None

    return {
        "movie_id": row.movie_id,
        "title": row.title,
        "genres": row.genres,
        "rating_count": row.rating_count,
        "avg_rating": row.avg_rating,
        "min_rating": row.min_rating,
        "max_rating": row.max_rating
    }


@app.get("/query/combined/search-with-rating")
def query_combined_search_with_rating(
    q: str = Query(default="romantic comedy about friendship"),
    top_k: int = Query(default=5, ge=1, le=50)
):
    start = time.perf_counter()

    vector = embedding_model.encode(q).tolist()

    pinecone_result = pinecone_index.query(
        vector=vector,
        top_k=top_k,
        include_metadata=True
    )

    combined_data = []

    for match in pinecone_result.get("matches", []):
        metadata = match.get("metadata", {})
        movie_id = int(metadata.get("movie_id"))

        summary = get_movie_summary(movie_id)

        combined_data.append({
            "movie_id": movie_id,
            "semantic_score": match.get("score"),
            "title_from_pinecone": metadata.get("title"),
            "genres_from_pinecone": metadata.get("genres"),
            "rating_summary_from_cassandra": summary
        })

    elapsed = round((time.perf_counter() - start) * 1000, 3)

    return {
        "source": "pinecone + cassandra",
        "query_type": "semantic_search_enriched_with_rating_summary",
        "query": q,
        "execution_time_ms": elapsed,
        "count": len(combined_data),
        "data": combined_data
    }


@app.get("/query/combined/popular-semantic")
def query_combined_popular_semantic(
    q: str = Query(default="action adventure superhero"),
    top_k: int = Query(default=20, ge=1, le=50),
    min_rating_count: int = Query(default=100)
):
    start = time.perf_counter()

    vector = embedding_model.encode(q).tolist()

    pinecone_result = pinecone_index.query(
        vector=vector,
        top_k=top_k,
        include_metadata=True
    )

    combined_data = []

    for match in pinecone_result.get("matches", []):
        metadata = match.get("metadata", {})
        movie_id = int(metadata.get("movie_id"))
        summary = get_movie_summary(movie_id)

        if summary and summary["rating_count"] >= min_rating_count:
            combined_data.append({
                "movie_id": movie_id,
                "title": summary["title"],
                "genres": summary["genres"],
                "semantic_score": match.get("score"),
                "rating_count": summary["rating_count"],
                "avg_rating": summary["avg_rating"]
            })

    combined_data = sorted(
        combined_data,
        key=lambda x: (x["semantic_score"], x["rating_count"]),
        reverse=True
    )

    elapsed = round((time.perf_counter() - start) * 1000, 3)

    return {
        "source": "pinecone + cassandra",
        "query_type": "popular_semantic_movie_search",
        "query": q,
        "execution_time_ms": elapsed,
        "count": len(combined_data),
        "data": combined_data
    }