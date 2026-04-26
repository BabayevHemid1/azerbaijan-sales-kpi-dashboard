from pathlib import Path

import numpy as np
import pandas as pd

try:
    import matplotlib
    import seaborn as sns

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    HAS_PLOTTING = True
except ModuleNotFoundError:
    HAS_PLOTTING = False


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "azerbaijan_kpi_sample.csv"
OUTPUT_DIR = BASE_DIR / "output" / "charts"


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["month"] = pd.to_datetime(df["month"])
    return df


def enrich_kpis(df: pd.DataFrame) -> pd.DataFrame:
    enriched = df.copy()
    enriched["attainment_rate"] = enriched["net_sales_azn"] / enriched["sales_target_azn"]
    enriched["gross_margin_pct"] = enriched["gross_profit_azn"] / enriched["net_sales_azn"]
    enriched["collection_rate"] = enriched["collections_azn"] / enriched["net_sales_azn"]
    enriched["on_time_delivery_rate"] = (
        enriched["on_time_deliveries"] / enriched["total_deliveries"]
    )
    enriched["sales_per_rep"] = enriched["net_sales_azn"] / enriched["sales_reps"]
    enriched["invoices_per_outlet"] = enriched["invoice_count"] / enriched["active_outlets"]
    enriched["outlet_growth_pct"] = enriched["new_outlets"] / enriched["active_outlets"]
    return enriched


def build_summary(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("month", as_index=False)
        .agg(
            sales_target_azn=("sales_target_azn", "sum"),
            net_sales_azn=("net_sales_azn", "sum"),
            gross_profit_azn=("gross_profit_azn", "sum"),
            collections_azn=("collections_azn", "sum"),
            invoice_count=("invoice_count", "sum"),
            on_time_deliveries=("on_time_deliveries", "sum"),
            total_deliveries=("total_deliveries", "sum"),
            active_outlets=("active_outlets", "sum"),
            sales_reps=("sales_reps", "sum"),
        )
        .assign(
            attainment_rate=lambda x: x["net_sales_azn"] / x["sales_target_azn"],
            gross_margin_pct=lambda x: x["gross_profit_azn"] / x["net_sales_azn"],
            collection_rate=lambda x: x["collections_azn"] / x["net_sales_azn"],
            on_time_delivery_rate=lambda x: x["on_time_deliveries"] / x["total_deliveries"],
            sales_per_rep=lambda x: x["net_sales_azn"] / x["sales_reps"],
        )
    )


def save_charts(df: pd.DataFrame, summary: pd.DataFrame) -> None:
    if not HAS_PLOTTING:
        print("Chart generation skipped because seaborn/matplotlib are not installed.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")
    saved_files = []

    plt.figure(figsize=(10, 5))
    sns.lineplot(data=summary, x="month", y="net_sales_azn", marker="o", label="Net Sales")
    sns.lineplot(
        data=summary,
        x="month",
        y="sales_target_azn",
        marker="o",
        linestyle="--",
        label="Target",
    )
    plt.title("Monthly Sales vs Target")
    plt.xlabel("Month")
    plt.ylabel("AZN")
    plt.tight_layout()
    chart_path = OUTPUT_DIR / "monthly_sales_vs_target.png"
    plt.savefig(chart_path, dpi=200)
    saved_files.append(chart_path)
    plt.close()

    latest_month = df["month"].max()
    latest_df = df[df["month"] == latest_month].sort_values("attainment_rate", ascending=False)

    plt.figure(figsize=(10, 5))
    sns.barplot(data=latest_df, x="city", y="attainment_rate")
    plt.axhline(1.0, color="red", linestyle="--", linewidth=1)
    plt.title(f"Target Attainment by City - {latest_month.strftime('%Y-%m')}")
    plt.xlabel("City")
    plt.ylabel("Attainment Rate")
    plt.tight_layout()
    chart_path = OUTPUT_DIR / "attainment_by_city_latest_month.png"
    plt.savefig(chart_path, dpi=200)
    saved_files.append(chart_path)
    plt.close()

    plt.figure(figsize=(10, 5))
    sns.scatterplot(
        data=df,
        x="collection_rate",
        y="gross_margin_pct",
        hue="channel",
        size="net_sales_azn",
        sizes=(50, 300),
    )
    plt.title("Collection Rate vs Gross Margin")
    plt.xlabel("Collection Rate")
    plt.ylabel("Gross Margin %")
    plt.tight_layout()
    chart_path = OUTPUT_DIR / "collection_vs_margin.png"
    plt.savefig(chart_path, dpi=200)
    saved_files.append(chart_path)
    plt.close()

    region_perf = (
        df.groupby("region", as_index=False)
        .agg(net_sales_azn=("net_sales_azn", "sum"), sales_reps=("sales_reps", "sum"))
        .assign(sales_per_rep=lambda x: x["net_sales_azn"] / x["sales_reps"])
        .sort_values("sales_per_rep", ascending=False)
    )

    plt.figure(figsize=(10, 5))
    sns.barplot(data=region_perf, x="region", y="sales_per_rep")
    plt.title("Sales Productivity by Region")
    plt.xlabel("Region")
    plt.ylabel("AZN per Sales Rep")
    plt.tight_layout()
    chart_path = OUTPUT_DIR / "sales_productivity_by_region.png"
    plt.savefig(chart_path, dpi=200)
    saved_files.append(chart_path)
    plt.close()

    print("\nSeaborn charts created:")
    for path in saved_files:
        print(f"- {path}")


def print_management_view(summary: pd.DataFrame) -> None:
    latest = summary.iloc[-1]
    print("\nManagement KPI Snapshot")
    print("-" * 40)
    print(f"Month: {latest['month'].strftime('%Y-%m')}")
    print(f"Net Sales: {latest['net_sales_azn']:,.0f} AZN")
    print(f"Target Achievement: {latest['attainment_rate']:.2%}")
    print(f"Gross Margin: {latest['gross_margin_pct']:.2%}")
    print(f"Collection Rate: {latest['collection_rate']:.2%}")
    print(f"On-Time Delivery: {latest['on_time_delivery_rate']:.2%}")
    print(f"Sales per Rep: {latest['sales_per_rep']:,.0f} AZN")


def main() -> None:
    df = enrich_kpis(load_data())
    summary = build_summary(df)
    save_charts(df, summary)
    print_management_view(summary)

    (BASE_DIR / "output").mkdir(parents=True, exist_ok=True)
    summary["month"] = summary["month"].dt.strftime("%Y-%m")
    summary.to_csv(BASE_DIR / "output" / "monthly_kpi_summary.csv", index=False)


if __name__ == "__main__":
    np.set_printoptions(suppress=True)
    main()
