-- SQL analytics queries for the products table
-- Run these after loading data into SQLite

-- 1. Average price by category
SELECT category, ROUND(AVG(price), 2) AS avg_price
FROM products
GROUP BY category
ORDER BY avg_price DESC;

-- 2. Product count by category
SELECT category, COUNT(*) AS product_count
FROM products
GROUP BY category
ORDER BY product_count DESC;

-- 3. Average rating by category
SELECT category, ROUND(AVG(rating_rate), 2) AS avg_rating
FROM products
GROUP BY category
ORDER BY avg_rating DESC;

-- 4. Top 5 most expensive products
SELECT id, title, category, price, rating_rate
FROM products
ORDER BY price DESC
LIMIT 5;

-- 5. Price range distribution
SELECT price_range, COUNT(*) AS product_count, ROUND(AVG(price), 2) AS avg_price
FROM products
GROUP BY price_range
ORDER BY
    CASE price_range
        WHEN 'Low' THEN 1
        WHEN 'Medium' THEN 2
        WHEN 'High' THEN 3
    END;
