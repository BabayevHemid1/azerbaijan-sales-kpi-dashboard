from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from python.kpi_analysis import build_summary, enrich_kpis, load_data


BASE_DIR = Path(__file__).resolve().parent


st.set_page_config(
    page_title="Azerbaijan KPI Dashboard",
    page_icon="📊",
    layout="wide",
)

sns.set_theme(style="whitegrid", palette="deep")


@st.cache_data
def get_data() -> pd.DataFrame:
    return enrich_kpis(load_data())


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")

    regions = st.sidebar.multiselect(
        "Region",
        sorted(df["region"].unique()),
        default=sorted(df["region"].unique()),
    )
    cities = st.sidebar.multiselect(
        "City",
        sorted(df["city"].unique()),
        default=sorted(df["city"].unique()),
    )
    channels = st.sidebar.multiselect(
        "Channel",
        sorted(df["channel"].unique()),
        default=sorted(df["channel"].unique()),
    )
    categories = st.sidebar.multiselect(
        "Product Category",
        sorted(df["product_category"].unique()),
        default=sorted(df["product_category"].unique()),
    )

    filtered = df[
        df["region"].isin(regions)
        & df["city"].isin(cities)
        & df["channel"].isin(channels)
        & df["product_category"].isin(categories)
    ].copy()
    return filtered


def format_pct(value: float) -> str:
    return f"{value:.2%}"


def main() -> None:
    st.title("Azerbaijan KPI Live Dashboard")
    st.caption("Interactive KPI monitoring for sales, margin, collections, delivery, and productivity.")

    df = get_data()
    filtered_df = apply_filters(df)

    if filtered_df.empty:
        st.warning("Selected filters returned no data.")
        return

    summary = build_summary(filtered_df)
    latest = summary.iloc[-1]

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Net Sales", f"{latest['net_sales_azn']:,.0f} AZN")
    col2.metric("Target Attainment", format_pct(latest["attainment_rate"]))
    col3.metric("Gross Margin", format_pct(latest["gross_margin_pct"]))
    col4.metric("Collection Rate", format_pct(latest["collection_rate"]))
    col5.metric("On-Time Delivery", format_pct(latest["on_time_delivery_rate"]))

    left, right = st.columns(2)

    with left:
        st.subheader("Monthly Sales vs Target")
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.lineplot(data=summary, x="month", y="net_sales_azn", marker="o", label="Net Sales", ax=ax)
        sns.lineplot(
            data=summary,
            x="month",
            y="sales_target_azn",
            marker="o",
            linestyle="--",
            label="Target",
            ax=ax,
        )
        ax.set_xlabel("Month")
        ax.set_ylabel("AZN")
        st.pyplot(fig, clear_figure=True)

    with right:
        st.subheader("Collection Rate vs Gross Margin")
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.scatterplot(
            data=filtered_df,
            x="collection_rate",
            y="gross_margin_pct",
            hue="channel",
            size="net_sales_azn",
            sizes=(60, 300),
            ax=ax,
        )
        ax.set_xlabel("Collection Rate")
        ax.set_ylabel("Gross Margin %")
        st.pyplot(fig, clear_figure=True)

    bottom_left, bottom_right = st.columns(2)

    latest_month = filtered_df["month"].max()
    latest_df = filtered_df[filtered_df["month"] == latest_month].sort_values(
        "attainment_rate", ascending=False
    )

    with bottom_left:
        st.subheader(f"Target Attainment by City - {latest_month.strftime('%Y-%m')}")
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.barplot(data=latest_df, x="city", y="attainment_rate", ax=ax)
        ax.axhline(1.0, color="red", linestyle="--", linewidth=1)
        ax.set_xlabel("City")
        ax.set_ylabel("Attainment Rate")
        st.pyplot(fig, clear_figure=True)

    with bottom_right:
        st.subheader("Sales Productivity by Region")
        region_perf = (
            filtered_df.groupby("region", as_index=False)
            .agg(net_sales_azn=("net_sales_azn", "sum"), sales_reps=("sales_reps", "sum"))
            .assign(sales_per_rep=lambda x: x["net_sales_azn"] / x["sales_reps"])
            .sort_values("sales_per_rep", ascending=False)
        )
        fig, ax = plt.subplots(figsize=(9, 4.5))
        sns.barplot(data=region_perf, x="region", y="sales_per_rep", ax=ax)
        ax.set_xlabel("Region")
        ax.set_ylabel("AZN per Sales Rep")
        st.pyplot(fig, clear_figure=True)

    st.subheader("Filtered KPI Data")
    grid_df = filtered_df.copy()
    grid_df["month"] = grid_df["month"].dt.strftime("%Y-%m")
    st.dataframe(grid_df, use_container_width=True)


if __name__ == "__main__":
    main()
