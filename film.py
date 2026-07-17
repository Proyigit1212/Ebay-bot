from movie import movies
from movie import genres
from movie import directors
from movie import movies_genres


# Her bir türle ilişkilendirilmiş film sayısıyla birlikte genre_id'lerin (tür_id) bir listesini döndürme
SELECT genre_id, COUNT(*) 
FROM movies_genres
GROUP BY genre_id

# director_id'lerin (yönetmen_id) ve yönettikleri film sayısının bir listesini döndürme
SELECT director_id, COUNT(*) 
FROM movies
GROUP BY director_id

# director_id'lerin ve filmlerinin ortalama bütçelerinin (avg_budget) bir listesini döndürme. Çıktı, ortalama bütçe değerine göre sıralanır
SELECT director_id, avg(budget) AS avg_budget
FROM moviess
GROUP BY director_id
ORDER BY avg_budget