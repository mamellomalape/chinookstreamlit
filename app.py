import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="Chinook Dashboard",
    page_icon="🎵",
    layout="wide"
)

DB_PATH = "Chinook_Sqlite.sqlite"

@st.cache_data
def run_query(query: str) -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(query, conn)
    finally:
        conn.close()
    return df

st.title("🎵 Chinook Database Dashboard")
st.markdown(
    '''
    This Streamlit app connects to the **Chinook SQLite database** and demonstrates
    how to display SQL results as tables and charts.
    '''
)

st.sidebar.header("About this Streamlit demo")
st.sidebar.write("Database: Chinook SQLite")
st.sidebar.write("Built with: Streamlit and SQLite ")

# Table: Top customers by spend
st.subheader("1. Top 10 Customers by Total Spending")

top_customers_sql = '''
SELECT
    c.CustomerId,
    c.FirstName || ' ' || c.LastName AS CustomerName,
    c.Country,
    ROUND(SUM(i.Total), 2) AS TotalSpent
FROM Customer c
JOIN Invoice i
    ON c.CustomerId = i.CustomerId
GROUP BY c.CustomerId, CustomerName, c.Country
ORDER BY TotalSpent DESC
LIMIT 10;
'''

top_customers_df = run_query(top_customers_sql)
st.dataframe(top_customers_df, use_container_width=True)


# Bar chart: Revenue by country

st.subheader("2. Revenue by Billing Country")

revenue_country_sql = '''
SELECT
    BillingCountry,
    ROUND(SUM(Total), 2) AS Revenue
FROM Invoice
GROUP BY BillingCountry
ORDER BY Revenue DESC;
'''

revenue_country_df = run_query(revenue_country_sql)

fig_bar = px.bar(
    revenue_country_df,
    x="BillingCountry",
    y="Revenue",
    title="Revenue by Country"
)
st.plotly_chart(fig_bar, use_container_width=True)


# Line graph: Monthly revenue

st.subheader("3. Monthly Revenue Trend")

monthly_revenue_sql = '''
SELECT
    substr(InvoiceDate, 1, 7) AS InvoiceMonth,
    ROUND(SUM(Total), 2) AS MonthlyRevenue
FROM Invoice
GROUP BY substr(InvoiceDate, 1, 7)
ORDER BY InvoiceMonth;
'''

monthly_revenue_df = run_query(monthly_revenue_sql)

fig_line = px.line(
    monthly_revenue_df,
    x="InvoiceMonth",
    y="MonthlyRevenue",
    markers=True,
    title="Monthly Revenue Over Time"
)
st.plotly_chart(fig_line, use_container_width=True)


# Pie chart: Tracks by genre

st.subheader("4. Share of Tracks by Genre")

genre_sql = '''
SELECT
    g.Name AS Genre,
    COUNT(t.TrackId) AS NumberOfTracks
FROM Genre g
JOIN Track t
    ON g.GenreId = t.GenreId
GROUP BY g.Name
ORDER BY NumberOfTracks DESC;
'''

genre_df = run_query(genre_sql)

fig_pie = px.pie(
    genre_df,
    names="Genre",
    values="NumberOfTracks",
    title="Distribution of Tracks by Genre"
)
st.plotly_chart(fig_pie, use_container_width=True)


# Donut chart: Revenue share by top countries

st.subheader("5. Revenue Share for Top 5 Countries")

top5_country_sql = '''
SELECT
    BillingCountry,
    ROUND(SUM(Total), 2) AS Revenue
FROM Invoice
GROUP BY BillingCountry
ORDER BY Revenue DESC
LIMIT 5;
'''

top5_country_df = run_query(top5_country_sql)

fig_donut = px.pie(
    top5_country_df,
    names="BillingCountry",
    values="Revenue",
    hole=0.5,
    title="Top 5 Countries by Revenue (Donut Chart)"
)
st.plotly_chart(fig_donut, use_container_width=True)


# Raw data

with st.expander("Show raw SQL result tables"):
    st.write("Top customers")
    st.dataframe(top_customers_df, use_container_width=True)

    st.write("Revenue by country")
    st.dataframe(revenue_country_df, use_container_width=True)

    st.write("Monthly revenue")
    st.dataframe(monthly_revenue_df, use_container_width=True)

    st.write("Tracks by genre")
    st.dataframe(genre_df, use_container_width=True)

    st.write("Top 5 countries by revenue")
    st.dataframe(top5_country_df, use_container_width=True)
