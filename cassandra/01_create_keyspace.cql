CREATE KEYSPACE IF NOT EXISTS streaming_film
WITH replication = {
  'class': 'SimpleStrategy',
  'replication_factor': 1
};