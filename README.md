# Mini Product Analytics

A small end-to-end data analytics project built for a **Data Scientist internship** (e.g. Ericsson Data Scientist Co-op). It fetches product data from an API, cleans it, loads it into a relational database, runs SQL analytics, trains a machine learning model, and exports a CSV for Power BI.

---

## Project Goal

Demonstrate core data science skills in a simple, interview-friendly project:

- API data ingestion
- Data cleaning with pandas
- **SQL + relational database (SQLite)**
- Exploratory analytics (pandas + SQL)
- Machine learning model development and evaluation
- **Unit testing with pytest**
- Power BI-ready stakeholder exports
- Pipeline logging and error handling

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **Python** | Main language and pipeline orchestration |
| **requests** | Fetch data from Fake Store API |
| **pandas** | Data cleaning and analytics |
| **SQLite** | Relational database (no install required) |
| **SQLAlchemy** | Database connection and data loading |
| **SQL** | Analytics queries in `sql/analytics_queries.sql` |
| **scikit-learn** | Linear Regression model |
| **pytest** | Unit testing |
| **logging** | Pipeline monitoring and troubleshooting |
| **Power BI** | Dashboard visualization (import CSV) |

**API:** [https://fakestoreapi.com/products](https://fakestoreapi.com/products)

---

## Pipeline

```
Fake Store API
      |
      v
  main.py
      |
      +---> Clean data (pandas)
      |
      +---> Load to SQLite (SQLAlchemy)
      |
      +---> Run SQL analytics (sql/analytics_queries.sql)
      |
      +---> Run pandas analytics
      |
      +---> Train ML model (Linear Regression)
      |
      v
powerbi_products_dataset.csv  --->  Power BI Dashboard
```

**Steps inside `main.py`:**

1. Fetch products from the API
2. Clean data and add `price_range`
3. Load data into SQLite (`data/products.db`)
4. Run SQL analytics queries
5. Run pandas analytics
6. Train and evaluate ML model
7. Export `powerbi_products_dataset.csv`

---

## Project Structure

```
mini-product-analytics/
├── main.py                      # Full pipeline (single entry point)
├── sql/
│   ├── create_tables.sql        # Database schema
│   └── analytics_queries.sql    # SQL analytics queries
├── tests/
│   └── test_main.py             # Unit tests (pytest)
├── data/
│   └── products.db              # Generated SQLite database
├── requirements.txt
├── pytest.ini
└── powerbi_products_dataset.csv # Generated Power BI export
```

---

## SQL Analytics

After loading data, the pipeline runs queries from `sql/analytics_queries.sql`:

1. Average price by category
2. Product count by category
3. Average rating by category
4. Top 5 most expensive products
5. Price range distribution

You can also run SQL manually:

```bash
sqlite3 data/products.db
```

```sql
SELECT category, AVG(price) AS avg_price
FROM products
GROUP BY category
ORDER BY avg_price DESC;
```

---

## Machine Learning Model

**Goal:** Predict product `price` from available features.

**Features:** `rating_rate`, `rating_count`, `category` (one-hot encoded)

**Model:** Linear Regression | **Metrics:** R2 Score, Mean Squared Error

---

## Power BI Dashboard Ideas

Import `powerbi_products_dataset.csv` into **Power BI Desktop**:

1. **Bar chart** — average `price` by `category`
2. **Donut chart** — product count by `category`
3. **Column chart** — average `rating_rate` by `category`
4. **Table** — `title`, `price`, `rating_rate`, `price_range`
5. **Slicer** — filter by `category` or `price_range`

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full pipeline
python main.py

# 3. Run unit tests
pytest tests/ -v

# 4. Import powerbi_products_dataset.csv into Power BI Desktop
```

---

## How This Relates to a Data Scientist Internship (Ericsson)

| Internship requirement | This project |
|------------------------|--------------|
| SQL and relational databases | SQLite + `sql/` queries |
| Python scripting | Full pipeline in `main.py` |
| Power BI dashboards | CSV export + dashboard ideas |
| AI/ML concepts | Linear Regression with evaluation |
| APIs | Fake Store REST API |
| Data loading & pipelines | API → clean → database → export |
| Unit testing | `tests/test_main.py` with pytest |
| Documentation | README + SQL files + code comments |
| Process-oriented work | Logging, error handling, structured classes |

---

## Author

Built as a portfolio project for Data Scientist internship applications.
