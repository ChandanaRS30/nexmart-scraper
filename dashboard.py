import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
import plotly.express as px

st.set_page_config(
    page_title="Product Data Pipeline Dashboard",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Product Data Scraping Pipeline")
st.markdown("Web scraping ETL pipeline demo — Books data extracted, cleaned, and loaded into SQLite")
st.divider()

# Load data from database
@st.cache_data
def load_data():
    engine = create_engine("sqlite:///books.db")
    with engine.connect() as conn:
        df = pd.read_sql(text("SELECT * FROM books"), conn)
    return df

df = load_data()

# KPI metrics
st.subheader("Pipeline Summary")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Products Scraped", len(df))
with col2:
    st.metric("In Stock", df["in_stock"].sum())
with col3:
    st.metric("Average Price", f"£{df['price_gbp'].mean():.2f}")
with col4:
    st.metric("Price Range", f"£{df['price_gbp'].min():.2f} - £{df['price_gbp'].max():.2f}")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Products by Price Category")
    fig1 = px.bar(
        df["price_category"].value_counts().reset_index(),
        x="price_category",
        y="count",
        title="Distribution by Price Category",
        labels={"price_category": "Category", "count": "Number of Products"},
        color="price_category",
        color_discrete_sequence=["#2ecc71", "#3498db", "#e74c3c", "#f39c12"]
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("Products by Rating")
    fig2 = px.pie(
        df["rating"].value_counts().reset_index(),
        values="count",
        names="rating",
        title="Rating Distribution",
        color_discrete_sequence=px.colors.sequential.Greens
    )
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Price Distribution")
    fig3 = px.histogram(
        df,
        x="price_gbp",
        nbins=20,
        title="Product Price Distribution",
        labels={"price_gbp": "Price (GBP)", "count": "Number of Products"},
        color_discrete_sequence=["#3498db"]
    )
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    st.subheader("Stock Availability")
    fig4 = px.pie(
        df["in_stock"].value_counts().reset_index(),
        values="count",
        names="in_stock",
        title="In Stock vs Out of Stock",
        color_discrete_sequence=["#2ecc71", "#e74c3c"]
    )
    st.plotly_chart(fig4, use_container_width=True)

st.divider()

st.subheader("Top 10 Most Expensive Products")
top10 = df.nlargest(10, "price_gbp")[["title", "price_gbp", "rating", "in_stock", "price_category"]]
st.dataframe(top10, use_container_width=True, hide_index=True)

st.divider()

st.subheader("Filter and Explore Products")
col1, col2 = st.columns(2)
with col1:
    min_price, max_price = st.slider(
        "Price Range (GBP)",
        float(df["price_gbp"].min()),
        float(df["price_gbp"].max()),
        (float(df["price_gbp"].min()), float(df["price_gbp"].max()))
    )
with col2:
    rating_filter = st.multiselect(
        "Rating",
        options=sorted(df["rating"].unique()),
        default=sorted(df["rating"].unique())
    )

filtered = df[
    (df["price_gbp"] >= min_price) &
    (df["price_gbp"] <= max_price) &
    (df["rating"].isin(rating_filter))
]

st.dataframe(
    filtered[["title", "price_gbp", "rating", "in_stock", "price_category"]],
    use_container_width=True,
    hide_index=True
)

st.caption(f"Showing {len(filtered)} of {len(df)} products | Data source: books.toscrape.com | Pipeline: Python, BeautifulSoup, Pandas, SQLite, Streamlit")