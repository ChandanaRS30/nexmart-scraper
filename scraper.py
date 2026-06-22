import requests
from bs4 import BeautifulSoup
import pandas as pd
from sqlalchemy import create_engine
import time

# ─── CONFIG ───────────────────────────────────────────
BASE_URL = "http://books.toscrape.com/catalogue/"
START_URL = "http://books.toscrape.com/catalogue/page-1.html"
DB_PATH = "sqlite:///books.db"
MAX_PAGES = 10  # scrape first 10 pages = 200 books

# ─── RATING MAP ───────────────────────────────────────
RATING_MAP = {
    "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5
}

# ─── SCRAPER ──────────────────────────────────────────
def scrape_page(url):
    """Scrape one page of books and return list of dicts."""
    response = requests.get(url, timeout=10)
    if response.status_code != 200:
        print(f"Failed to fetch {url}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    books = []

    for article in soup.select("article.product_pod"):
        title = article.select_one("h3 a")["title"]
        price = article.select_one("p.price_color").text.strip()
        price_clean = float(price.replace("£", "").replace("Â", "").strip())
        rating_word = article.select_one("p.star-rating")["class"][1]
        rating = RATING_MAP.get(rating_word, 0)
        availability = article.select_one("p.availability").text.strip()
        link = BASE_URL + article.select_one("h3 a")["href"].replace("../", "")

        books.append({
            "title": title,
            "price_gbp": price_clean,
            "rating": rating,
            "availability": availability,
            "url": link
        })

    return books

def get_next_page(url):
    """Get URL of next page or None if last page."""
    response = requests.get(url, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")
    next_btn = soup.select_one("li.next a")
    if next_btn:
        return BASE_URL + next_btn["href"]
    return None

def scrape_all_pages(start_url, max_pages):
    """Scrape multiple pages and return all books."""
    all_books = []
    url = start_url
    page = 1

    while url and page <= max_pages:
        print(f"Scraping page {page}: {url}")
        books = scrape_page(url)
        all_books.extend(books)
        url = get_next_page(url)
        page += 1
        time.sleep(0.5)  # polite delay

    return all_books

# ─── DATA CLEANING ────────────────────────────────────
def clean_data(df):
    """Clean and validate scraped data."""
    # Remove duplicates
    df = df.drop_duplicates(subset=["title"])

    # Standardise availability
    df["in_stock"] = df["availability"].str.contains("In stock", case=False)

    # Add price categories
    df["price_category"] = pd.cut(
        df["price_gbp"],
        bins=[0, 10, 25, 50, 100],
        labels=["Budget", "Mid-range", "Premium", "Luxury"]
    )

    # Validate prices
    df = df[df["price_gbp"] > 0]

    # Round prices
    df["price_gbp"] = df["price_gbp"].round(2)

    return df

# ─── DATABASE LOAD ────────────────────────────────────
def load_to_db(df, db_path):
    """Load cleaned dataframe into SQLite database."""
    engine = create_engine(db_path)
    df.to_sql("books", engine, if_exists="replace", index=False)
    print(f"Loaded {len(df)} records into database.")

# ─── MAIN ─────────────────────────────────────────────
if __name__ == "__main__":
    print("Starting web scraping pipeline...")

    # Extract
    print("\n[1/3] Extracting data from website...")
    raw_books = scrape_all_pages(START_URL, MAX_PAGES)
    df_raw = pd.DataFrame(raw_books)
    print(f"Scraped {len(df_raw)} books.")

    # Transform
    print("\n[2/3] Cleaning and validating data...")
    df_clean = clean_data(df_raw)
    print(f"Clean dataset: {len(df_clean)} records.")
    print(df_clean.head())

    # Load
    print("\n[3/3] Loading into database...")
    load_to_db(df_clean, DB_PATH)

    print("\nPipeline complete!")
    print(f"Data saved to books.db")