"""
Mini Product Analytics
End-to-end analytics project for a Data Scientist internship interview.

Pipeline: API -> Pandas -> SQLite/SQL -> ML -> Power BI CSV
"""

import logging
import re
from pathlib import Path

import pandas as pd
import requests
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
API_URL = "https://fakestoreapi.com/products"
OUTPUT_CSV = "powerbi_products_dataset.csv"
DATABASE_PATH = PROJECT_ROOT / "data" / "products.db"
CREATE_TABLES_SQL = PROJECT_ROOT / "sql" / "create_tables.sql"
ANALYTICS_QUERIES_SQL = PROJECT_ROOT / "sql" / "analytics_queries.sql"

KEEP_COLUMNS = ["id", "title", "price", "category", "rating_rate", "rating_count"]
REQUIRED_COLUMNS = KEEP_COLUMNS + ["price_range"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------------
# 1. Data Fetching
# -----------------------------------------------------------------------------
class ProductFetcher:
    """Fetches product data from the Fake Store API."""

    def __init__(self, api_url: str = API_URL):
        self.api_url = api_url

    def fetch(self) -> list[dict]:
        """Download products from the API and return raw JSON data."""
        print("\n[1] Fetching product data from Fake Store API...")
        try:
            response = requests.get(self.api_url, timeout=30)
            response.raise_for_status()
            products = response.json()
        except requests.RequestException as error:
            logger.error("API request failed: %s", error)
            raise

        print(f"    Fetched {len(products)} products.")
        logger.info("Fetched %s products from API", len(products))
        return products


# -----------------------------------------------------------------------------
# 2. Data Cleaning
# -----------------------------------------------------------------------------
class DataCleaner:
    """Cleans raw API data and prepares a pandas DataFrame."""

    @staticmethod
    def assign_price_range(price: float) -> str:
        """Classify price into Low, Medium, or High buckets."""
        if price < 50:
            return "Low"
        if price <= 150:
            return "Medium"
        return "High"

    def clean(self, products: list[dict]) -> pd.DataFrame:
        """Convert JSON to DataFrame, clean values, and add price_range."""
        print("\n[2] Converting to pandas DataFrame...")
        df = pd.DataFrame(products)

        # Flatten nested rating object
        df["rating_rate"] = df["rating"].apply(
            lambda x: x.get("rate") if isinstance(x, dict) else None
        )
        df["rating_count"] = df["rating"].apply(
            lambda x: x.get("count") if isinstance(x, dict) else None
        )

        df = df[KEEP_COLUMNS]

        print("\n[3] Cleaning data...")
        df["price"] = pd.to_numeric(df["price"], errors="coerce")
        df["rating_rate"] = pd.to_numeric(df["rating_rate"], errors="coerce")
        df["rating_count"] = pd.to_numeric(df["rating_count"], errors="coerce")

        before_count = len(df)
        df = df.dropna(subset=KEEP_COLUMNS)
        print(f"    Removed {before_count - len(df)} rows with missing values.")
        print(f"    Clean dataset: {len(df)} products.")
        logger.info("Clean dataset ready with %s rows", len(df))

        df["price_range"] = df["price"].apply(self.assign_price_range)
        return df[REQUIRED_COLUMNS]


# -----------------------------------------------------------------------------
# 3. Database Loading (SQL + SQLite)
# -----------------------------------------------------------------------------
class DatabaseLoader:
    """Loads cleaned data into a SQLite relational database using SQLAlchemy."""

    def __init__(self, database_path: Path = DATABASE_PATH):
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{self.database_path}")

    def create_tables(self) -> None:
        """Execute create_tables.sql to set up the database schema."""
        sql_script = CREATE_TABLES_SQL.read_text(encoding="utf-8")
        with self.engine.begin() as connection:
            for statement in self._split_sql_statements(sql_script):
                connection.execute(text(statement))
        logger.info("Database tables created at %s", self.database_path)

    def load(self, df: pd.DataFrame, table_name: str = "products") -> None:
        """Create tables and load the cleaned DataFrame into SQLite."""
        print("\n[4] Loading data into SQLite database...")
        try:
            self.create_tables()
            df.to_sql(table_name, self.engine, if_exists="replace", index=False)
            print(f"    Loaded {len(df)} rows into '{table_name}' table.")
            print(f"    Database file: {self.database_path}")
            logger.info("Loaded %s rows into table '%s'", len(df), table_name)
        except SQLAlchemyError as error:
            logger.error("Database load failed: %s", error)
            raise

    @staticmethod
    def _split_sql_statements(sql_script: str) -> list[str]:
        """Split a SQL file into individual executable statements."""
        statements = re.split(r";\s*\n", sql_script.strip())
        return [statement.strip() for statement in statements if statement.strip()]


# -----------------------------------------------------------------------------
# 4. SQL Analytics
# -----------------------------------------------------------------------------
class SQLAnalytics:
    """Runs analytics queries from sql/analytics_queries.sql."""

    def __init__(self, engine):
        self.engine = engine

    def run(self) -> None:
        """Execute each SQL query and print the results."""
        print("\n" + "=" * 55)
        print("  SQL ANALYTICS RESULTS")
        print("=" * 55)

        sql_script = ANALYTICS_QUERIES_SQL.read_text(encoding="utf-8")
        queries = DatabaseLoader._split_sql_statements(sql_script)

        for index, query in enumerate(queries, start=1):
            title_match = re.search(r"--\s*\d+\.\s*(.+)", query)
            title = title_match.group(1) if title_match else f"Query {index}"
            print(f"\n--- {title} ---")

            result = pd.read_sql(text(query), self.engine)
            print(result.to_string(index=False))
            logger.info("Executed SQL query: %s", title)


# -----------------------------------------------------------------------------
# 5. Pandas Analytics
# -----------------------------------------------------------------------------
class ProductAnalytics:
    """Runs pandas groupby analysis and prints results."""

    def run(self, df: pd.DataFrame) -> None:
        """Print average price, counts, ratings, and top expensive products."""
        print("\n" + "=" * 55)
        print("  PANDAS ANALYTICS RESULTS")
        print("=" * 55)

        print("\n--- Average Price by Category ---")
        avg_price = (
            df.groupby("category")["price"]
            .mean()
            .round(2)
            .sort_values(ascending=False)
        )
        print(avg_price.to_string())

        print("\n--- Product Count by Category ---")
        product_count = df.groupby("category").size().sort_values(ascending=False)
        print(product_count.to_string())

        print("\n--- Average Rating by Category ---")
        avg_rating = (
            df.groupby("category")["rating_rate"]
            .mean()
            .round(2)
            .sort_values(ascending=False)
        )
        print(avg_rating.to_string())

        print("\n--- Top 5 Most Expensive Products ---")
        top_expensive = df.nlargest(5, "price")[
            ["id", "title", "category", "price", "rating_rate"]
        ]
        print(top_expensive.to_string(index=False))


# -----------------------------------------------------------------------------
# 6. Machine Learning
# -----------------------------------------------------------------------------
class PricePredictor:
    """Trains a Linear Regression model to predict product price."""

    def train_and_evaluate(self, df: pd.DataFrame) -> dict[str, float]:
        """Train model, evaluate on test set, and return metrics."""
        print("\n" + "=" * 55)
        print("  MACHINE LEARNING MODEL")
        print("=" * 55)

        category_encoded = pd.get_dummies(df["category"], prefix="category")
        features = pd.concat([df[["rating_rate", "rating_count"]], category_encoded], axis=1)
        target = df["price"]

        x_train, x_test, y_train, y_test = train_test_split(
            features, target, test_size=0.2, random_state=42
        )

        model = LinearRegression()
        model.fit(x_train, y_train)
        predictions = model.predict(x_test)

        metrics = {
            "r2_score": r2_score(y_test, predictions),
            "mse": mean_squared_error(y_test, predictions),
        }

        print("\n--- Model Evaluation ---")
        print(f"R2 Score:            {metrics['r2_score']:.4f}")
        print(f"Mean Squared Error:  {metrics['mse']:.4f}")
        print("\n(R2 closer to 1.0 = better fit | Lower MSE = better predictions)")
        logger.info("Model metrics - R2: %.4f, MSE: %.4f", metrics["r2_score"], metrics["mse"])

        return metrics


# -----------------------------------------------------------------------------
# 7. Power BI Export
# -----------------------------------------------------------------------------
class PowerBIExporter:
    """Exports the cleaned dataset as a Power BI-ready CSV file."""

    def __init__(self, output_path: str = OUTPUT_CSV):
        self.output_path = output_path

    def export(self, df: pd.DataFrame) -> None:
        """Save DataFrame to CSV for Power BI import."""
        print("\n" + "=" * 55)
        print("  POWER BI EXPORT")
        print("=" * 55)

        df.to_csv(self.output_path, index=False)
        print(f"\nExported {len(df)} rows to '{self.output_path}'")
        print("Import this file into Power BI Desktop to build your dashboard.")
        logger.info("Exported Power BI dataset to %s", self.output_path)


# -----------------------------------------------------------------------------
# Pipeline Runner
# -----------------------------------------------------------------------------
def main() -> None:
    """Run the full analytics pipeline end-to-end."""
    print("=" * 55)
    print("  MINI PRODUCT ANALYTICS")
    print("=" * 55)

    products = ProductFetcher().fetch()
    df = DataCleaner().clean(products)

    database = DatabaseLoader()
    database.load(df)
    SQLAnalytics(database.engine).run()

    ProductAnalytics().run(df)
    PricePredictor().train_and_evaluate(df)
    PowerBIExporter().export(df)

    print("\n" + "=" * 55)
    print("  Pipeline complete!")
    print("=" * 55)


if __name__ == "__main__":
    main()
