USE streaming_film;

-- Query berdasarkan movie_id
SELECT *
FROM ratings_by_movie
WHERE movie_id = 1
LIMIT 10;

-- Query aktivitas rating berdasarkan bulan
SELECT *
FROM ratings_by_month
WHERE rating_month = '2000-11'
LIMIT 10;

-- Query rating berdasarkan genre dan bulan
SELECT *
FROM ratings_by_genre_month
WHERE genre = 'Comedy'
AND rating_month = '2000-11'
LIMIT 10;

-- Query ringkasan rating film
SELECT *
FROM movie_rating_summary
WHERE movie_id = 1;

-- Query top film berdasarkan jumlah rating
SELECT *
FROM movie_rating_summary_by_count
WHERE bucket = 'all'
LIMIT 10;

SELECT *
FROM ratings_raw
WHERE rating_month = '2000-11'
ALLOW FILTERING;