# Implementasi Multimodal Database untuk Sistem Pencarian dan Analisis Aktivitas Streaming Film Menggunakan Pinecone, Apache Cassandra, dan FastAPI

## Deskripsi Proyek

Proyek ini merupakan implementasi Tugas Besar mata kuliah Rekayasa dan Organisasi Sistem Big Data dengan topik Eksplorasi Multimodal Database. Sistem ini dibangun menggunakan dua jenis database NoSQL yang berbeda, yaitu Pinecone sebagai vector database dan Apache Cassandra sebagai wide-column database. Selain itu, sistem ini juga menggunakan FastAPI sebagai query aggregator untuk menghubungkan user dengan kedua database.

Domain yang digunakan adalah streaming film. Dataset yang digunakan berasal dari MovieLens 25M. Data metadata film seperti title, genres, dan tags dimasukkan ke Pinecone dalam bentuk vector embedding untuk mendukung pencarian semantik. Sementara itu, data rating pengguna dimasukkan ke Apache Cassandra untuk mendukung query analitik berbasis jumlah rating, waktu, genre, dan ringkasan rating film.

## Komponen Sistem

| Komponen | Teknologi | Fungsi |
|---|---|---|
| DB NoSQL 1 | Pinecone | Menyimpan embedding metadata film untuk semantic search |
| DB NoSQL 2 | Apache Cassandra | Menyimpan data rating dan ringkasan rating film |
| Query Aggregator | FastAPI | Menghubungkan user dengan Pinecone dan Cassandra |
| Container | Docker Desktop | Menjalankan Cassandra secara lokal |
| Bahasa Pemrograman | Python | Preprocessing, load data, dan API |
| Model Embedding | all-MiniLM-L6-v2 | Mengubah teks film menjadi vector embedding |

## Arsitektur Sistem

```text
User
  |
  v
FastAPI Query Aggregator
  |
  |-- Pinecone Vector Database
  |     - Semantic search berdasarkan title, genres, dan tags
  |
  |-- Apache Cassandra
  |     - Query rating, summary, dan agregasi data film
  |
  v
Response JSON ke User
```

## Dataset

Dataset yang digunakan adalah MovieLens 25M. File utama yang digunakan:

| File | Keterangan |
|---|---|
| movies.csv | Metadata film berisi movieId, title, dan genres |
| ratings.csv | Data rating pengguna berisi userId, movieId, rating, dan timestamp |
| tags.csv | Data tag yang diberikan pengguna terhadap film |
| links.csv | Relasi MovieLens ID dengan IMDb ID dan TMDb ID |

Hasil preprocessing:

| File Output | Jumlah Data | Tujuan |
|---|---:|---|
| movies_pinecone.csv | 10.000 baris | Data metadata film untuk Pinecone |
| ratings_cassandra.csv | 500.000 baris | Data rating pengguna untuk Cassandra |
| movie_rating_summary.csv | 17.466 baris | Data ringkasan rating film untuk Cassandra |

## Struktur Folder

```text
multimodal-streaming-film/
│
├── app/
│   └── main.py
│
├── cassandra/
│   ├── 01_create_keyspace.cql
│   ├── 02_create_tables.cql
│   ├── 03_crud_examples.cql
│   └── 04_queries.cql
│
├── data/
│   ├── raw/
│   │   ├── movies.csv
│   │   ├── ratings.csv
│   │   ├── tags.csv
│   │   └── links.csv
│   │
│   └── processed/
│       ├── movies_pinecone.csv
│       ├── ratings_cassandra.csv
│       ├── movie_rating_summary.csv
│       └── benchmark_results.csv
│
├── scripts/
│   ├── preprocess_dataset.py
│   ├── load_cassandra.py
│   ├── create_pinecone_index.py
│   ├── load_pinecone.py
│   ├── query_pinecone.py
│   └── benchmark_queries.py
│
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .env
```

## Instalasi dan Setup

### 1. Clone Repository

```bash
git clone https://github.com/USERNAME/NAMA_REPOSITORY.git
cd NAMA_REPOSITORY
```

### 2. Membuat Virtual Environment

Untuk Windows PowerShell:

```bash
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

Untuk CMD:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependency

```bash
pip install -r requirements.txt
```

### 4. Menjalankan Cassandra dengan Docker

Pastikan Docker Desktop sudah berjalan, lalu jalankan:

```bash
docker compose up -d
```

Cek container Cassandra:

```bash
docker ps
```

Container Cassandra yang digunakan pada implementasi ini bernama:

```text
cassandra-local
```

### 5. Membuat Keyspace Cassandra

```bash
docker cp cassandra/01_create_keyspace.cql cassandra-local:/01_create_keyspace.cql
docker exec -it cassandra-local cqlsh -f /01_create_keyspace.cql
```

### 6. Membuat Tabel Cassandra

```bash
docker cp cassandra/02_create_tables.cql cassandra-local:/02_create_tables.cql
docker exec -it cassandra-local cqlsh -f /02_create_tables.cql
```

### 7. Menjalankan CRUD Cassandra

```bash
docker cp cassandra/03_crud_examples.cql cassandra-local:/03_crud_examples.cql
docker exec -it cassandra-local cqlsh -f /03_crud_examples.cql
```

## Konfigurasi Environment

Buat file `.env` pada root project.

```env
PINECONE_API_KEY=isi_api_key_pinecone_anda
PINECONE_INDEX_NAME=movie-semantic-index
CASSANDRA_HOST=127.0.0.1
CASSANDRA_PORT=9042
CASSANDRA_KEYSPACE=streaming_film
```

Catatan penting: file `.env` tidak boleh diunggah ke GitHub karena berisi API key.

## Preprocessing Dataset

Letakkan file dataset MovieLens ke folder:

```text
data/raw/
```

File yang harus tersedia:

```text
movies.csv
ratings.csv
tags.csv
links.csv
```

Jalankan preprocessing:

```bash
python scripts/preprocess_dataset.py
```

Hasil preprocessing:

```text
movies_pinecone.csv: 10000 rows
ratings_cassandra.csv: 500000 rows
movie_rating_summary.csv: 17466 rows
```

## Load Data ke Cassandra

Jalankan:

```bash
python scripts/load_cassandra.py
```

Hasil implementasi:

| Proses | Jumlah Data | Durasi |
|---|---:|---:|
| Load ratings | 500.000 baris | 1 jam 53 menit 15 detik |
| Load summary | 17.466 baris | 1 menit 41 detik |

Jika terjadi error pada `cassandra-driver` karena Python versi baru, jalankan:

```bash
pip install pyasyncore
```

## Setup dan Load Data ke Pinecone

### 1. Membuat Index Pinecone

```bash
python scripts/create_pinecone_index.py
```

Index yang digunakan:

```text
movie-semantic-index
```

Konfigurasi index:

| Field | Nilai |
|---|---|
| Dimension | 384 |
| Metric | cosine |
| Model Embedding | all-MiniLM-L6-v2 |

### 2. Load Data ke Pinecone

```bash
python scripts/load_pinecone.py
```

Hasil implementasi:

| Proses | Jumlah Data | Durasi |
|---|---:|---:|
| Embedding movies | 10.000 data | 3 menit 26 detik |
| Upsert Pinecone | 100 batch | 3 menit 45 detik |

## Menjalankan Query Aggregator

Jalankan FastAPI:

```bash
uvicorn app.main:app --reload
```

Jika berhasil, server berjalan pada:

```text
http://127.0.0.1:8000
```

Dokumentasi API dapat diakses melalui:

```text
http://127.0.0.1:8000/docs
```

## Endpoint API

| Endpoint | Database | Fungsi |
|---|---|---|
| `/` | FastAPI | Mengecek status query aggregator |
| `/query/cassandra/top-rated?limit=10` | Cassandra | Menampilkan film dengan jumlah rating tertinggi |
| `/query/pinecone/search?q=space adventure science fiction&top_k=5` | Pinecone | Melakukan semantic search film |
| `/query/combined/search-with-rating?q=romantic comedy about friendship&top_k=5` | Pinecone dan Cassandra | Menggabungkan semantic search dengan ringkasan rating |

## Contoh Query

### 1. Query Cassandra

```bash
http://127.0.0.1:8000/query/cassandra/top-rated?limit=10
```

Contoh hasil:

| movie_id | title | rating_count | avg_rating |
|---:|---|---:|---:|
| 318 | Shawshank Redemption, The (1994) | 1701 | 4.426 |
| 356 | Forrest Gump (1994) | 1694 | 4.024 |
| 296 | Pulp Fiction (1994) | 1675 | 4.176 |
| 593 | Silence of the Lambs, The (1991) | 1568 | 4.120 |
| 2571 | Matrix, The (1999) | 1496 | 4.144 |

### 2. Query Pinecone

```bash
http://127.0.0.1:8000/query/pinecone/search?q=space%20adventure%20science%20fiction&top_k=5
```

Contoh hasil:

| movie_id | title | genres | score |
|---:|---|---|---:|
| 7743 | Explorers (1985) | Adventure, Children, Sci-Fi | 0.572 |
| 3745 | Titan A.E. (2000) | Action, Adventure, Animation, Children, Sci-Fi | 0.540 |
| 26834 | Philadelphia Experiment II (1993) | Action, Adventure, Sci-Fi | 0.530 |
| 2311 | 2010: The Year We Make Contact (1984) | Sci-Fi | 0.526 |
| 3175 | Galaxy Quest (1999) | Adventure, Comedy, Sci-Fi | 0.526 |

### 3. Query Gabungan

```bash
http://127.0.0.1:8000/query/combined/search-with-rating?q=romantic%20comedy%20about%20friendship&top_k=5
```

Query gabungan bekerja dengan alur:

1. FastAPI menerima query dari user.
2. Pinecone mencari film yang relevan secara semantik.
3. FastAPI mengambil `movie_id` dari hasil Pinecone.
4. Cassandra mengambil ringkasan rating berdasarkan `movie_id`.
5. FastAPI menggabungkan hasil dari Pinecone dan Cassandra.
6. Hasil akhir dikembalikan ke user dalam format JSON.

## Benchmark Performa

Benchmark dilakukan sebanyak 5 kali pengulangan untuk masing-masing query.

| Query | Repeat | Average Time | Minimum Time | Maximum Time |
|---|---:|---:|---:|---:|
| Cassandra Top Rated | 5 | 132.319 ms | 14.471 ms | 539.754 ms |
| Pinecone Semantic Search | 5 | 537.567 ms | 313.120 ms | 1356.591 ms |
| Combined Query | 5 | 369.366 ms | 291.620 ms | 454.893 ms |

## Desain Indexing

### Cassandra

Indexing pada Cassandra dilakukan melalui desain primary key, partition key, clustering key, dan denormalisasi tabel.

| Tabel | Partition Key | Clustering Key | Fungsi |
|---|---|---|---|
| ratings_by_movie | movie_id | rating_month, rating_timestamp, user_id | Query rating berdasarkan film |
| ratings_by_month | rating_month | movie_id, rating_timestamp, user_id | Query rating berdasarkan bulan |
| ratings_by_genre_month | genre, rating_month | movie_id, rating_timestamp, user_id | Query rating berdasarkan genre dan bulan |
| movie_rating_summary | movie_id | Tidak ada | Query ringkasan rating film |
| movie_rating_summary_by_count | bucket | rating_count, movie_id | Query top film berdasarkan jumlah rating |

### Pinecone

Indexing pada Pinecone dilakukan menggunakan dense vector index.

| Field | Jenis | Fungsi |
|---|---|---|
| values | Dense vector | Pencarian semantik |
| movie_id | Metadata | Kunci penghubung dengan Cassandra |
| title | Metadata | Menampilkan judul film |
| genres | Metadata | Menampilkan dan memfilter genre |
| tags | Metadata | Memperkaya makna pencarian |
| text | Metadata | Teks dasar pembentukan embedding |

## Optimasi Query

Strategi optimasi yang digunakan:

1. Denormalisasi tabel Cassandra berdasarkan pola query.
2. Query Cassandra diarahkan ke partition key.
3. Clustering key digunakan untuk mengurutkan data.
4. Query dibatasi menggunakan `LIMIT`.
5. Query Pinecone dibatasi menggunakan `top_k`.
6. Query gabungan menggunakan `movie_id` sebagai kunci integrasi.
7. FastAPI mengambil data yang diperlukan saja.
8. Caching sederhana dapat digunakan untuk ringkasan rating film.

## Hasil dan Kesimpulan

Sistem multimodal database berhasil dibangun menggunakan Pinecone, Apache Cassandra, dan FastAPI. Pinecone berhasil digunakan untuk pencarian semantik film berdasarkan title, genres, dan tags. Cassandra berhasil digunakan untuk menyimpan dan mengambil data rating pengguna dalam jumlah besar. FastAPI berhasil berperan sebagai query aggregator yang menghubungkan user dengan kedua database.

Hasil pengujian menunjukkan bahwa sistem mampu menjalankan tiga jenis query utama, yaitu query ke Cassandra, query ke Pinecone, dan query gabungan antara Pinecone dan Cassandra. Dengan demikian, sistem telah memenuhi kebutuhan tugas besar eksplorasi multimodal database.

## Anggota Kelompok

| Nama | NIM |
|---|---|
| Destina Bekti Setyaningsih | 2311110018 |
| Diah Intan Nuraini | 2311110046 |
| Renna Novaria W | 2311110047 |

## Catatan Keamanan

File berikut tidak boleh diunggah ke GitHub:

```text
.env
venv/
data/raw/
data/processed/
__pycache__/
```

Alasannya, file `.env` berisi API key Pinecone, folder `venv` berisi environment lokal, dan folder dataset berukuran besar.
