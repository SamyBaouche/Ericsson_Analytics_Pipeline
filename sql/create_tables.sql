-- Create products table for Mini Product Analytics (SQLite)

CREATE TABLE IF NOT EXISTS products (
    id            INTEGER PRIMARY KEY,
    title         TEXT NOT NULL,
    price         REAL NOT NULL,
    category      TEXT NOT NULL,
    rating_rate   REAL NOT NULL,
    rating_count  INTEGER NOT NULL,
    price_range   TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_products_category ON products (category);
