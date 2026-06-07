USE streaming_film;

INSERT INTO movie_rating_summary (
    movie_id, title, genres, rating_count, avg_rating, min_rating, max_rating
) VALUES (
    999999, 'Contoh Film Tubes (2026)', 'Drama|Technology', 10, 4.5, 3.5, 5.0
);

UPDATE movie_rating_summary
SET rating_count = 15,
    avg_rating = 4.6
WHERE movie_id = 999999;

SELECT *
FROM movie_rating_summary
WHERE movie_id = 999999;

DELETE FROM movie_rating_summary
WHERE movie_id = 999999;