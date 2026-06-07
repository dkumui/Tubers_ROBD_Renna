import os
from dotenv import load_dotenv
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))

model = SentenceTransformer("all-MiniLM-L6-v2")

# INSERT
text = "Title: Contoh Film AI. Genres: Sci-Fi, Drama. Tags: artificial intelligence future technology"
vector = model.encode(text).tolist()

index.upsert(vectors=[
    {
        "id": "999999",
        "values": vector,
        "metadata": {
            "movie_id": 999999,
            "title": "Contoh Film AI",
            "genres": "Sci-Fi|Drama",
            "tags": "artificial intelligence future technology",
            "text": text
        }
    }
])

# UPDATE
updated_text = "Title: Contoh Film AI Revisi. Genres: Sci-Fi, Technology. Tags: artificial intelligence robot future"
updated_vector = model.encode(updated_text).tolist()

index.upsert(vectors=[
    {
        "id": "999999",
        "values": updated_vector,
        "metadata": {
            "movie_id": 999999,
            "title": "Contoh Film AI Revisi",
            "genres": "Sci-Fi|Technology",
            "tags": "artificial intelligence robot future",
            "text": updated_text
        }
    }
])

# QUERY
query_vector = model.encode("film tentang artificial intelligence dan robot").tolist()

result = index.query(
    vector=query_vector,
    top_k=5,
    include_metadata=True
)

print(result)

# DELETE
index.delete(ids=["999999"])