# Power BI Model and Dashboard Guide

## Recommended Use Case

This dashboard is designed for an Azerbaijan-based FMCG distributor or retail sales operation that wants to monitor sales, profitability, collections, delivery service, and market expansion.

## Data Model

### Fact Table

- `fact_kpi_sales`

### Dimension Tables

- `dim_date`
- `dim_region`
- `dim_channel`
- `dim_product`
- `dim_team`

## Recommended Relationships

- `fact_kpi_sales[date_key]` -> `dim_date[date_key]`
- `fact_kpi_sales[region_key]` -> `dim_region[region_key]`
- `fact_kpi_sales[channel_key]` -> `dim_channel[channel_key]`
- `fact_kpi_sales[product_key]` -> `dim_product[product_key]`
- `fact_kpi_sales[team_key]` -> `dim_team[team_key]`

## Suggested DAX Measures

```DAX
Net Sales = SUM(fact_kpi_sales[net_sales_azn])

Sales Target = SUM(fact_kpi_sales[sales_target_azn])

Target Attainment % = DIVIDE([Net Sales], [Sales Target], 0)

Gross Profit = SUM(fact_kpi_sales[gross_profit_azn])

Gross Margin % = DIVIDE([Gross Profit], [Net Sales], 0)

Collections = SUM(fact_kpi_sales[collections_azn])

Collection Rate % = DIVIDE([Collections], [Net Sales], 0)

On Time Deliveries = SUM(fact_kpi_sales[on_time_deliveries])

Total Deliveries = SUM(fact_kpi_sales[total_deliveries])

On Time Delivery % = DIVIDE([On Time Deliveries], [Total Deliveries], 0)

Sales Reps = SUM(fact_kpi_sales[sales_reps])

Sales per Rep = DIVIDE([Net Sales], [Sales Reps], 0)

Active Outlets = SUM(fact_kpi_sales[active_outlets])

New Outlets = SUM(fact_kpi_sales[new_outlets])
```

## Dashboard Pages

### 1. Executive Overview

- KPI cards: Net Sales, Target Attainment %, Gross Margin %, Collection Rate %, On Time Delivery %
- Line chart: Net Sales vs Target by month
- Map or filled map: Net Sales by city
- Column chart: Sales by channel

### 2. Sales Performance

- Matrix: city, team, channel, product category
- Bar chart: Sales per rep by region
- Trend chart: month-over-month sales growth
- Decomposition tree: sales by region -> channel -> category

### 3. Operational Quality

- KPI cards: On Time Delivery %, Invoice Count, Active Outlets, New Outlets
- Bar chart: On time delivery by city
- Scatter chart: Collection Rate % vs Gross Margin %
- Exception table: units below threshold

## Threshold Recommendation

- Target Attainment %: green >= 100%, amber 95% to 99.9%, red < 95%
- Collection Rate %: green >= 96%, amber 94% to 95.9%, red < 94%
- On Time Delivery %: green >= 95%, amber 93% to 94.9%, red < 93%
- Gross Margin %: define per category because beverage, dairy, snacks, and household products can differ

## Azerbaijan Localization Notes

- Currency should be shown in AZN
- Use local sales geography such as Baku, Ganja, Sumqayit, Lankaran, Mingachevir, and Nakhchivan
- Add channel analysis for modern trade, traditional trade, and wholesale
- If needed, build a distributor or branch security rule by region
