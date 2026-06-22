## Features

- Multi-page web scraping with polite crawl delay
- Structured data extraction: title, price, rating, availability
- Data cleaning: duplicate removal, type validation, price normalisation
- Price categorisation: Budget, Mid-range, Premium, Luxury
- SQLite database storage via SQLAlchemy
- Interactive Streamlit dashboard with filters and KPI metrics
- Plotly charts: price distribution, rating breakdown, stock availability

## Tech Stack

- Python 3.x
- requests + BeautifulSoup4 (web scraping)
- Pandas (data cleaning and transformation)
- SQLAlchemy (database ORM)
- SQLite (local database storage)
- Streamlit (dashboard framework)
- Plotly (interactive charts)

## Getting Started

### Installation

```bash
git clone https://github.com/ChandanaRS30/nexmart-scraper.git
cd nexmart-scraper
pip install -r requirements.txt
```

### Run the scraper

```bash
python scraper.py
```

This scrapes 200 products across 10 pages and loads them into books.db

### Run the dashboard

```bash
python -m streamlit run dashboard.py
```

Open http://localhost:8501 in your browser.

## Dashboard

- Total products scraped
- In stock count
- Average price and price range
- Price category distribution
- Rating distribution
- Price histogram
- Stock availability
- Top 10 most expensive products
- Interactive price and rating filters

## Data Source

http://books.toscrape.com — a free, legal practice website 
designed for web scraping education and development.

## Real-world Application

This pipeline architecture directly mirrors how product data 
is collected from manufacturer and retailer websites in B2B 
e-commerce platforms — extracting structured product information, 
validating data quality, and making it available for downstream 
analytics and distribution.

## Author

Chandana Ravi Shankar
M.Sc. Information Technology, University of Stuttgart
chandanaravishankar30@gmail.com
