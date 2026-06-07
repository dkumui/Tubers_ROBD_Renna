import os
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "movie-semantic-index")

def main():
    if not PINECONE_API_KEY:
        raise ValueError("PINECONE_API_KEY belum diisi di file .env")

    pc = Pinecone(api_key=PINECONE_API_KEY)

    existing_indexes = [idx["name"] for idx in pc.list_indexes()]

    if INDEX_NAME not in existing_indexes:
        pc.create_index(
            name=INDEX_NAME,
            dimension=384,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
        print(f"Index {INDEX_NAME} berhasil dibuat.")
    else:
        print(f"Index {INDEX_NAME} sudah ada.")

if __name__ == "__main__":
    main()