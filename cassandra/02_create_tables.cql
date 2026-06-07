USE streaming_film;

CREATE TABLE IF NOT EXISTS ratings_by_movie (
    movie_id int,
    rating_month text,
    rating_timestamp bigint,
    user_id int,
    rating double,
    rating_date text,
    title text,
    genres text,
    PRIMARY KEY ((movie_id), rating_month, rating_timestamp, user_id)
) WITH CLUSTERING ORDER BY (rating_month DESC, rating_timestamp DESC, user_id ASC);

CREATE TABLE IF NOT EXISTS ratings_by_month (
    rating_month text,
    movie_id int,
    rating_timestamp bigint,
    user_id int,
    rating double,
    rating_date text,
    title text,
    genres text,
    PRIMARY KEY ((rating_month), movie_id, rating_timestamp, user_id)
) WITH CLUSTERING ORDER BY (movie_id ASC, rating_timestamp DESC, user_id ASC);

CREATE TABLE IF NOT EXISTS ratings_by_genre_month (
    genre text,
    rating_month text,
    movie_id int,
    rating_timestamp bigint,
    user_id int,
    rating double,
    title text,
    PRIMARY KEY ((genre, rating_month), movie_id, rating_timestamp, user_id)
) WITH CLUSTERING ORDER BY (movie_id ASC, rating_timestamp DESC, user_id ASC);

CREATE TABLE IF NOT EXISTS movie_rating_summary (
    movie_id int PRIMARY KEY,
    title text,
    genres text,
    rating_count int,
    avg_rating double,
    min_rating double,
    max_rating double
);

CREATE TABLE IF NOT EXISTS movie_rating_summary_by_count (
    bucket text,
    rating_count int,
    movie_id int,
    title text,
    genres text,
    avg_rating double,
    PRIMARY KEY ((bucket), rating_count, movie_id)
) WITH CLUSTERING ORDER BY (rating_count DESC, movie_id ASC);