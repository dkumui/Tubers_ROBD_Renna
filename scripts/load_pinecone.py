import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from tqdm import tqdm
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "movie-semantic-index")

DATA_PATH = Path("data/processed/movies_pinecone.csv")
BATCH_SIZE = 100

def chunks(data, size):
    for i in range(0, len(data), size):
        yield data[i:i + size]

def main():
    if not PINECONE_API_KEY:
        raise ValueError("PINECONE_API_KEY belum diisi di file .env")

    df = pd.read_csv(DATA_PATH)
    df = df.fillna("")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(INDEX_NAME)

    records = []

    for row in tqdm(df.itertuples(index=False), total=len(df), desc="Embedding movies"):
        movie_id = int(row.movieId)
        title = str(row.title)
        genres = str(row.genres)
        tags_joined = str(row.tags_joined)
        text = str(row.text_for_embedding)

        vector = model.encode(text).tolist()

        records.append({
            "id": str(movie_id),
            "values": vector,
            "metadata": {
                "movie_id": movie_id,
                "title": title,
                "genres": genres,
                "tags": tags_joined[:1000],
                "text": text[:2000]
            }
        })

    for batch in tqdm(list(chunks(records, BATCH_SIZE)), desc="Upsert Pinecone"):
        index.upsert(vectors=batch)

    print("Load data Pinecone selesai.")

if __name__ == "__main__":
    main()