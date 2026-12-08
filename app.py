
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Retail Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# PROFESSIONAL STYLING
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #F4F6F8;
        color: #1F2937;
    }

    [data-testid="stSidebar"] {
        background-color: #163042;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    .main-title {
        color: #0F2740;
        font-size: 30px;
        font-weight: 800;
        letter-spacing: -0.6px;
    }

    .subtitle {
        color: #5B6B7A;
        font-size: 15px;
        margin-bottom: 12px;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #D9E2EC;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 39, 64, 0.06);
    }

    div[data-testid="stMetricLabel"] {
        color: #4B5563 !important;
        font-weight: 600 !important;
        font-size: 14px !important;
    }

    div[data-testid="stMetricValue"] {
        color: #111827 !important;
        font-weight: 800 !important;
        font-size: 32px !important;
    }

    h2, h3 {
        color: #0F2740;
    }

    .insight-card {
        background: white;
        padding: 16px;
        border-radius: 10px;
        border-left: 4px solid #287F8C;
        margin-bottom: 12px;
        color: #1F2937;
        box-shadow: 0 2px 6px rgba(0,0,0,0.03);
    }

    button[kind="tab"] {
        color: #374151 !important;
        font-weight: 600 !important;
    }

    button[kind="tab"][aria-selected="true"] {
        color: #E4572E !important;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# DATA LOADING
# ==========================================

@st.cache_data
def load_data(file):
    data = pd.read_csv(file)

    data["order_date"] = pd.to_datetime(
        data["order_date"]
    )

    data["year"] = data["order_date"].dt.year
    data["month"] = data["order_date"].dt.month

    data["profit_margin"] = np.where(
        data["sales"] != 0,
        data["profit"] / data["sales"] * 100,
        0
    )

    return data


st.sidebar.title("RETAIL INTELLIGENCE")
st.sidebar.caption("Business Performance Analytics")

uploaded_file = st.sidebar.file_uploader(
    "Upload Superstore CSV",
    type=["csv"]
)

default_file = Path(__file__).parent / "superstore_cleaned.csv"

if uploaded_file is not None:
    df = load_data(uploaded_file)

elif default_file.exists():
    df = load_data(default_file)

else:
    st.info(
        "Upload superstore_cleaned.csv using the sidebar "
        "or place it in the same folder as app.py."
    )
    st.stop()

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.divider()
st.sidebar.subheader("Dashboard Filters")

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()

date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

years = sorted(df["year"].unique())
regions = sorted(df["region"].unique())
categories = sorted(df["category"].unique())
segments = sorted(df["segment"].unique())

selected_years = st.sidebar.multiselect(
    "Year",
    years,
    default=years
)

selected_regions = st.sidebar.multiselect(
    "Region",
    regions,
    default=regions
)

selected_categories = st.sidebar.multiselect(
    "Category",
    categories,
    default=categories
)

selected_segments = st.sidebar.multiselect(
    "Customer segment",
    segments,
    default=segments
)

# ==========================================
# APPLY FILTERS
# ==========================================

filtered = df[
    (df["order_date"].dt.date >= start_date) &
    (df["order_date"].dt.date <= end_date) &
    (df["year"].isin(selected_years)) &
    (df["region"].isin(selected_regions)) &
    (df["category"].isin(selected_categories)) &
    (df["segment"].isin(selected_segments))
].copy()

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ==========================================
# COMMON CALCULATIONS
# ==========================================

revenue = filtered["sales"].sum()
profit = filtered["profit"].sum()
quantity = filtered["quantity"].sum()
transactions = len(filtered)

margin = (
    profit / revenue * 100
    if revenue != 0 else 0
)

loss_count = int(
    (filtered["profit"] < 0).sum()
)

loss_rate = (
    loss_count / transactions * 100
    if transactions else 0
)

# ==========================================
# DASHBOARD HEADER
# ==========================================

st.markdown(
    '<div class="main-title">RETAIL BUSINESS PERFORMANCE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Executive Sales & Profitability Intelligence | 2014–2017'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

# ==========================================
# KPI CARDS
# ==========================================

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "Total Revenue",
    f"${revenue/1e6:.2f}M"
)

k2.metric(
    "Net Profit",
    f"${profit/1000:.1f}K"
)

k3.metric(
    "Profit Margin",
    f"{margin:.2f}%"
)

k4.metric(
    "Units Sold",
    f"{quantity:,.0f}"
)

k5.metric(
    "Transactions",
    f"{transactions:,}"
)

st.write("")

# ==========================================
# DASHBOARD TABS
# ==========================================

overview, products, customers, regions_tab, leakage = st.tabs([
    "Executive Overview",
    "Product Analytics",
    "Customer Analytics",
    "Regional Analytics",
    "Profit Leakage"
])

# ==========================================
# TAB 1: EXECUTIVE OVERVIEW
# ==========================================

with overview:

    st.subheader("Business Performance Overview")

    st.caption(
        "Revenue and profit performance across the selected period."
    )

    monthly = (
        filtered.groupby(
            pd.Grouper(key="order_date", freq="MS")
        )
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum")
        )
        .reset_index()
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.area(
            monthly,
            x="order_date",
            y="Revenue",
            color_discrete_sequence=["#287F8C"],
            title="Monthly Revenue Trend"
        )

        fig.update_traces(
            line_width=3,
            fillcolor="rgba(40,127,140,0.13)"
        )

        fig.update_layout(
            template="plotly_white",
            height=390,
            yaxis_tickprefix="$",
            hovermode="x unified"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        fig = px.line(
            monthly,
            x="order_date",
            y="Profit",
            markers=True,
            color_discrete_sequence=["#D39A55"],
            title="Monthly Profit Trend"
        )

        fig.update_traces(line_width=3)

        fig.update_layout(
            template="plotly_white",
            height=390,
            yaxis_tickprefix="$",
            hovermode="x unified"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Category Performance")

    category_data = (
        filtered.groupby("category")
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum")
        )
        .reset_index()
    )

    category_data["Margin"] = (
        category_data["Profit"] /
        category_data["Revenue"] * 100
    )

    fig = px.bar(
        category_data,
        x="category",
        y="Revenue",
        color="Margin",
        color_continuous_scale="Teal",
        text=category_data["Revenue"].apply(
            lambda x: f"${x/1000:.0f}K"
        ),
        hover_data=["Profit", "Margin"],
        title="Revenue by Product Category"
    )

    fig.update_layout(
        template="plotly_white",
        height=430,
        coloraxis_colorbar_title="Margin (%)"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Dynamic business insights

    best_category = category_data.loc[
        category_data["Margin"].idxmax()
    ]

    weakest_category = category_data.loc[
        category_data["Margin"].idxmin()
    ]

    st.subheader("Executive Insights")

    st.markdown(
        f"""
        <div class="insight-card">
        <b>Strongest category:</b>
        {best_category['category']} generates the highest
        profit margin at {best_category['Margin']:.2f}%.
        </div>

        <div class="insight-card">
        <b>Improvement opportunity:</b>
        {weakest_category['category']} has the lowest
        category margin at {weakest_category['Margin']:.2f}%.
        </div>

        <div class="insight-card">
        <b>Transaction risk:</b>
        {loss_count:,} transactions are loss-making,
        representing {loss_rate:.2f}% of filtered transactions.
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# TAB 2: PRODUCT ANALYTICS
# ==========================================

with products:

    st.subheader("Product Portfolio Performance")

    product_data = (
        filtered.groupby("sub_category")
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum"),
            Quantity=("quantity", "sum")
        )
        .reset_index()
    )

    product_data["Margin"] = (
        product_data["Profit"] /
        product_data["Revenue"] * 100
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.bar(
            product_data.sort_values("Profit"),
            x="Profit",
            y="sub_category",
            orientation="h",
            color="Profit",
            color_continuous_scale=[
                "#B94E48",
                "#F4F0E8",
                "#23836D"
            ],
            color_continuous_midpoint=0,
            title="Net Profit by Subcategory",
            hover_data=["Revenue", "Margin"]
        )

        fig.update_layout(
            template="plotly_white",
            height=650,
            xaxis_tickprefix="$"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        fig = px.treemap(
            product_data,
            path=["sub_category"],
            values="Revenue",
            color="Margin",
            color_continuous_scale=[
                "#B94E48",
                "#F4F0E8",
                "#23836D"
            ],
            color_continuous_midpoint=0,
            hover_data=["Profit", "Margin"],
            title="Revenue and Product Profitability"
        )

        fig.update_layout(
            template="plotly_white",
            height=650
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Product Performance Table")

    st.dataframe(
        product_data.sort_values(
            "Profit",
            ascending=False
        ).round(2),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# TAB 3: CUSTOMER ANALYTICS
# ==========================================

with customers:

    st.subheader("Customer Segment Performance")

    segment_data = (
        filtered.groupby("segment")
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum"),
            Quantity=("quantity", "sum")
        )
        .reset_index()
    )

    segment_data["Margin"] = (
        segment_data["Profit"] /
        segment_data["Revenue"] * 100
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.bar(
            segment_data,
            x="segment",
            y="Revenue",
            color="segment",
            text_auto=".3s",
            color_discrete_sequence=[
                "#287F8C",
                "#D39A55",
                "#7185A5"
            ],
            title="Revenue by Customer Segment"
        )

        fig.update_layout(
            template="plotly_white",
            showlegend=False,
            height=420,
            yaxis_tickprefix="$"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        fig = px.bar(
            segment_data,
            x="segment",
            y="Margin",
            color="Margin",
            color_continuous_scale="Teal",
            text_auto=".2f",
            title="Profit Margin by Segment"
        )

        fig.update_layout(
            template="plotly_white",
            height=420,
            yaxis_ticksuffix="%"
        )

        st.plotly_chart(fig, use_container_width=True)

    # Segment x category profitability heatmap

    matrix = (
        filtered.groupby(["segment", "category"])
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum")
        )
        .reset_index()
    )

    matrix["Margin"] = (
        matrix["Profit"] /
        matrix["Revenue"] * 100
    )

    pivot = matrix.pivot(
        index="segment",
        columns="category",
        values="Margin"
    )

    fig = px.imshow(
        pivot,
        color_continuous_scale=[
            "#B94E48",
            "#F4F0E8",
            "#23836D"
        ],
        color_continuous_midpoint=0,
        text_auto=".2f",
        aspect="auto",
        title="Customer Segment × Product Profitability"
    )

    fig.update_layout(
        template="plotly_white",
        height=430
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# TAB 4: REGIONAL ANALYTICS
# ==========================================

with regions_tab:

    st.subheader("Geographic Business Performance")

    regional = (
        filtered.groupby("region")
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum")
        )
        .reset_index()
    )

    regional["Margin"] = (
        regional["Profit"] /
        regional["Revenue"] * 100
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.bar(
            regional.sort_values("Revenue"),
            x="Revenue",
            y="region",
            orientation="h",
            color="Revenue",
            color_continuous_scale="Blues",
            title="Revenue by Region"
        )

        fig.update_layout(
            template="plotly_white",
            height=400,
            xaxis_tickprefix="$"
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:

        fig = px.bar(
            regional.sort_values("Margin"),
            x="Margin",
            y="region",
            orientation="h",
            color="Margin",
            color_continuous_scale="Teal",
            title="Regional Profit Margin"
        )

        fig.update_layout(
            template="plotly_white",
            height=400,
            xaxis_ticksuffix="%"
        )

        st.plotly_chart(fig, use_container_width=True)

    # State map

    state_codes = {
        "Alabama":"AL", "Arizona":"AZ",
        "Arkansas":"AR", "California":"CA",
        "Colorado":"CO", "Connecticut":"CT",
        "Delaware":"DE", "District of Columbia":"DC",
        "Florida":"FL", "Georgia":"GA",
        "Idaho":"ID", "Illinois":"IL",
        "Indiana":"IN", "Iowa":"IA",
        "Kansas":"KS", "Kentucky":"KY",
        "Louisiana":"LA", "Maine":"ME",
        "Maryland":"MD", "Massachusetts":"MA",
        "Michigan":"MI", "Minnesota":"MN",
        "Mississippi":"MS", "Missouri":"MO",
        "Montana":"MT", "Nebraska":"NE",
        "Nevada":"NV", "New Hampshire":"NH",
        "New Jersey":"NJ", "New Mexico":"NM",
        "New York":"NY", "North Carolina":"NC",
        "North Dakota":"ND", "Ohio":"OH",
        "Oklahoma":"OK", "Oregon":"OR",
        "Pennsylvania":"PA", "Rhode Island":"RI",
        "South Carolina":"SC", "South Dakota":"SD",
        "Tennessee":"TN", "Texas":"TX",
        "Utah":"UT", "Vermont":"VT",
        "Virginia":"VA", "Washington":"WA",
        "West Virginia":"WV", "Wisconsin":"WI",
        "Wyoming":"WY"
    }

    state_data = (
        filtered.groupby("state")
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum")
        )
        .reset_index()
    )

    state_data["State_Code"] = (
        state_data["state"].map(state_codes)
    )

    state_data = state_data.dropna(
        subset=["State_Code"]
    )

    fig = px.choropleth(
        state_data,
        locations="State_Code",
        locationmode="USA-states",
        color="Revenue",
        color_continuous_scale=[
            "#B7D2E8",
            "#78A9D0",
            "#3D7FB5",
            "#1E5688",
            "#10385C"
        ],
        hover_name="state",
        hover_data=["Revenue", "Profit"],
        scope="usa",
        title="US State-Level Revenue Performance"
    )

    fig.update_layout(
        template="plotly_white",
        height=650,
        geo=dict(
            bgcolor="white",
            projection_type="albers usa"
        )
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# TAB 5: PROFIT LEAKAGE
# ==========================================

with leakage:

    st.subheader("Profit Leakage Investigation")

    loss_data = filtered[
        filtered["profit"] < 0
    ].copy()

    gross_loss = abs(
        loss_data["profit"].sum()
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Loss-Making Transactions",
        f"{len(loss_data):,}"
    )

    c2.metric(
        "Gross Transaction Losses",
        f"${gross_loss:,.0f}"
    )

    c3.metric(
        "Loss Transaction Rate",
        f"{loss_rate:.2f}%"
    )

    leakage_data = (
        loss_data.groupby("sub_category")
        .agg(
            Gross_Loss=("profit", lambda x: abs(x.sum())),
            Transactions=("profit", "size")
        )
        .reset_index()
        .sort_values("Gross_Loss", ascending=False)
        .head(10)
        .sort_values("Gross_Loss")
    )

    fig = px.bar(
        leakage_data,
        x="Gross_Loss",
        y="sub_category",
        orientation="h",
        color="Gross_Loss",
        color_continuous_scale=[
            "#F2C6C3",
            "#B94E48"
        ],
        text_auto=",.0f",
        hover_data=["Transactions"],
        title="Top 10 Subcategories by Gross Transaction Loss"
    )

    fig.update_layout(
        template="plotly_white",
        height=600,
        xaxis_tickprefix="$"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Gross transaction losses represent the sum of "
        "negative-profit transactions, not net subcategory losses."
    )

    st.subheader("Loss-Making Transactions")

    st.dataframe(
        loss_data[
            [
                "order_date",
                "region",
                "category",
                "sub_category",
                "segment",
                "sales",
                "profit",
                "quantity"
            ]
        ].sort_values(
            "profit"
        ).head(100).round(2),
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# DOWNLOAD FILTERED DATA
# ==========================================

st.sidebar.divider()
st.sidebar.subheader("Export Data")

csv_data = filtered.to_csv(
    index=False
).encode("utf-8")

st.sidebar.download_button(
    label="Download Filtered Data",
    data=csv_data,
    file_name="filtered_sales_data.csv",
    mime="text/csv",
    use_container_width=True
)

st.sidebar.caption(
    f"{len(filtered):,} records available for export"
)

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "RETAIL INTELLIGENCE | Sales Analytics Project | "
    "Data period: 2014–2017"
)

st.caption(
    "Source: Superstore cleaned dataset. "
    "Profit margin is calculated using total profit divided by total revenue."
)
