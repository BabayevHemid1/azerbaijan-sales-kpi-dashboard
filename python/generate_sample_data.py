from pathlib import Path

import numpy as np
import pandas as pd


def build_dataset() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    base_rows = [
        ("Absheron", "Baku", "Modern Trade", "Beverages", "Team East", 148, 8, 245000),
        ("West", "Ganja", "Traditional Trade", "Snacks", "Team West", 102, 5, 156000),
        ("Absheron", "Sumqayit", "Wholesale", "Dairy", "Team North", 88, 4, 132000),
        ("South", "Lankaran", "Traditional Trade", "Beverages", "Team South", 76, 4, 98000),
        ("Central", "Mingachevir", "Wholesale", "Household", "Team Central", 63, 3, 84000),
        ("Nakhchivan", "Nakhchivan", "Traditional Trade", "Snacks", "Team Nakhchivan", 41, 2, 59000),
    ]

    records = []
    months = pd.period_range("2025-01", "2025-06", freq="M")
    for month_idx, month in enumerate(months):
        growth = 1 + (month_idx * 0.02)
        for region, city, channel, category, team, outlets, reps, target in base_rows:
            sales_target = int(target * growth)
            seasonality = rng.normal(1.0, 0.03)
            net_sales = int(sales_target * seasonality)
            margin_rate = rng.uniform(0.205, 0.245)
            gross_profit = int(net_sales * margin_rate)
            collections = int(net_sales * rng.uniform(0.935, 0.975))
            invoice_count = int((outlets * 3.8) + rng.integers(40, 90))
            total_deliveries = int(invoice_count * rng.uniform(0.96, 1.01))
            on_time_deliveries = int(total_deliveries * rng.uniform(0.91, 0.98))
            new_outlets = int(rng.integers(1, 8))
            active_outlets = int(outlets + month_idx + rng.integers(0, 3))

            records.append(
                {
                    "month": str(month),
                    "region": region,
                    "city": city,
                    "channel": channel,
                    "product_category": category,
                    "sales_team": team,
                    "active_outlets": active_outlets,
                    "sales_reps": reps,
                    "sales_target_azn": sales_target,
                    "net_sales_azn": net_sales,
                    "gross_profit_azn": gross_profit,
                    "collections_azn": collections,
                    "invoice_count": invoice_count,
                    "on_time_deliveries": on_time_deliveries,
                    "total_deliveries": total_deliveries,
                    "new_outlets": new_outlets,
                }
            )

    return pd.DataFrame(records)


if __name__ == "__main__":
    df = build_dataset()
    out_path = Path(__file__).resolve().parents[1] / "data" / "azerbaijan_kpi_sample.csv"
    df.to_csv(out_path, index=False)
    print(f"Sample data written to {out_path}")
