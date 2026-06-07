import time
import requests
import pandas as pd

BASE_URL = "http://127.0.0.1:8000"

TESTS = [
    {
        "name": "Cassandra Top Rated",
        "url": f"{BASE_URL}/query/cassandra/top-rated?limit=10"
    },
    {
        "name": "Pinecone Semantic Search",
        "url": f"{BASE_URL}/query/pinecone/search?q=space%20adventure%20science%20fiction&top_k=10"
    },
    {
        "name": "Combined Query",
        "url": f"{BASE_URL}/query/combined/search-with-rating?q=romantic%20comedy%20friendship&top_k=10"
    }
]

def run_test(name, url, repeat=5):
    times = []

    for _ in range(repeat):
        start = time.perf_counter()
        response = requests.get(url, timeout=60)
        end = time.perf_counter()

        response.raise_for_status()
        times.append((end - start) * 1000)

    return {
        "query": name,
        "repeat": repeat,
        "avg_time_ms": round(sum(times) / len(times), 3),
        "min_time_ms": round(min(times), 3),
        "max_time_ms": round(max(times), 3)
    }

def main():
    results = []

    for test in TESTS:
        print(f"Testing: {test['name']}")
        results.append(run_test(test["name"], test["url"]))

    df = pd.DataFrame(results)
    df.to_csv("data/processed/benchmark_results.csv", index=False)
    print(df)

if __name__ == "__main__":
    main()