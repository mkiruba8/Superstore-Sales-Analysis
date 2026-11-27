
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Superstore Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Superstore Sales Analysis Dashboard")
st.write("Interactive analysis of Superstore sales and profitability.")

@st.cache_data
def load_data():
    return pd.read_csv("superstore_sales.csv")

try:
    df = load_data()

    # Find columns even if their names use different capitalization
    def find_column(names):
        lookup = {c.strip().lower(): c for c in df.columns}
        for name in names:
            if name.lower() in lookup:
                return lookup[name.lower()]
        return None

    date_col = find_column(["Order Date", "Order_Date"])
    sales_col = find_column(["Sales"])
    profit_col = find_column(["Profit"])
    discount_col = find_column(["Discount"])
    category_col = find_column(["Category", "Product Category"])
    region_col = find_column(["Region"])
    segment_col = find_column(["Segment", "Customer Segment"])

    if not sales_col or not profit_col:
        st.error("Sales or Profit column was not found. Please check your CSV column names.")
        st.write("Available columns:", list(df.columns))
        st.stop()

    df[sales_col] = pd.to_numeric(df[sales_col], errors="coerce")
    df[profit_col] = pd.to_numeric(df[profit_col], errors="coerce")
    df = df.dropna(subset=[sales_col, profit_col])

    # KPI cards
    st.subheader("Business Overview")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Sales", f"{df[sales_col].sum():,.2f}")
    c2.metric("Total Profit", f"{df[profit_col].sum():,.2f}")
    c3.metric("Total Orders / Records", f"{len(df):,}")

    st.divider()

    # Monthly sales
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        monthly = (
            df.dropna(subset=[date_col])
            .assign(Month=lambda x: x[date_col].dt.to_period("M").astype(str))
            .groupby("Month")[sales_col]
            .sum()
        )
        st.subheader("1. Monthly Sales Trend")
        st.line_chart(monthly)

    # Category sales and profit
    if category_col:
        category = df.groupby(category_col)[[sales_col, profit_col]].sum()
        st.subheader("2. Category-wise Sales and Profit")
        st.bar_chart(category)

        st.subheader("3. Category-wise Profit")
        st.bar_chart(category[profit_col])

    # Regional analysis
    if region_col:
        regional = df.groupby(region_col)[[sales_col, profit_col]].sum()
        st.subheader("4. Regional Performance")
        st.bar_chart(regional)

    # Customer segment analysis
    if segment_col:
        segment = df.groupby(segment_col)[[sales_col, profit_col]].sum()
        st.subheader("5. Customer Segment Analysis")
        st.bar_chart(segment)

    # Discount vs profit
    if discount_col:
        df[discount_col] = pd.to_numeric(df[discount_col], errors="coerce")
        scatter_data = df.dropna(subset=[discount_col, profit_col])
        st.subheader("6. Discount vs Profit")
        st.scatter_chart(
            scatter_data,
            x=discount_col,
            y=profit_col
        )

        # Discount band analysis
        st.subheader("7. Discount Band Analysis")
        scatter_data = scatter_data.copy()
        scatter_data["Discount Band"] = pd.cut(
            scatter_data[discount_col],
            bins=[-0.001, 0.1, 0.2, 0.3, 0.5, 1.0],
            labels=["0–10%", "10–20%", "20–30%", "30–50%", "50–100%"]
        )
        band_profit = scatter_data.groupby(
            "Discount Band", observed=False
        )[profit_col].sum()
        st.bar_chart(band_profit)

    st.divider()
    st.subheader("Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    st.success("Superstore Sales Dashboard loaded successfully!")

except FileNotFoundError:
    st.error("Dataset not found. Keep superstore_sales.csv in the same folder as app.py.")
except Exception as e:
    st.error(f"Something went wrong: {e}")
