/* 1. Monthly executive KPI summary */
SELECT
    d.month_code,
    SUM(f.sales_target_azn) AS sales_target_azn,
    SUM(f.net_sales_azn) AS net_sales_azn,
    ROUND(SUM(f.net_sales_azn) / NULLIF(SUM(f.sales_target_azn), 0), 4) AS attainment_rate,
    ROUND(SUM(f.gross_profit_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) AS gross_margin_pct,
    ROUND(SUM(f.collections_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) AS collection_rate,
    ROUND(SUM(f.on_time_deliveries) / NULLIF(SUM(f.total_deliveries), 0), 4) AS on_time_delivery_rate
FROM fact_kpi_sales f
JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.month_code
ORDER BY d.month_code;

/* 2. City-level KPI scorecard */
SELECT
    d.month_code,
    r.city_name,
    SUM(f.net_sales_azn) AS net_sales_azn,
    ROUND(SUM(f.net_sales_azn) / NULLIF(SUM(f.sales_target_azn), 0), 4) AS attainment_rate,
    ROUND(SUM(f.collections_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) AS collection_rate,
    ROUND(SUM(f.gross_profit_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) AS gross_margin_pct,
    ROUND(SUM(f.net_sales_azn) / NULLIF(SUM(f.sales_reps), 0), 2) AS sales_per_rep_azn
FROM fact_kpi_sales f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_region r ON r.region_key = f.region_key
GROUP BY d.month_code, r.city_name
ORDER BY d.month_code, net_sales_azn DESC;

/* 3. Channel performance ranking */
SELECT
    d.month_code,
    c.channel_name,
    SUM(f.net_sales_azn) AS net_sales_azn,
    ROUND(SUM(f.gross_profit_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) AS gross_margin_pct,
    ROUND(SUM(f.collections_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) AS collection_rate,
    DENSE_RANK() OVER (
        PARTITION BY d.month_code
        ORDER BY SUM(f.net_sales_azn) DESC
    ) AS sales_rank
FROM fact_kpi_sales f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_channel c ON c.channel_key = f.channel_key
GROUP BY d.month_code, c.channel_name
ORDER BY d.month_code, sales_rank;

/* 4. Exception view for weak-performing units */
SELECT
    d.month_code,
    r.city_name,
    t.sales_team_name,
    ROUND(SUM(f.net_sales_azn) / NULLIF(SUM(f.sales_target_azn), 0), 4) AS attainment_rate,
    ROUND(SUM(f.collections_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) AS collection_rate,
    ROUND(SUM(f.on_time_deliveries) / NULLIF(SUM(f.total_deliveries), 0), 4) AS on_time_delivery_rate
FROM fact_kpi_sales f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_region r ON r.region_key = f.region_key
JOIN dim_team t ON t.team_key = f.team_key
GROUP BY d.month_code, r.city_name, t.sales_team_name
HAVING ROUND(SUM(f.net_sales_azn) / NULLIF(SUM(f.sales_target_azn), 0), 4) < 0.95
    OR ROUND(SUM(f.collections_azn) / NULLIF(SUM(f.net_sales_azn), 0), 4) < 0.94
    OR ROUND(SUM(f.on_time_deliveries) / NULLIF(SUM(f.total_deliveries), 0), 4) < 0.93
ORDER BY d.month_code, r.city_name;

/* 5. Suggested Power BI source view */
CREATE OR REPLACE VIEW vw_kpi_monthly AS
SELECT
    d.month_code,
    d.quarter_code,
    d.year_no,
    r.region_name,
    r.city_name,
    c.channel_name,
    p.product_category,
    t.sales_team_name,
    f.active_outlets,
    f.sales_reps,
    f.sales_target_azn,
    f.net_sales_azn,
    f.gross_profit_azn,
    f.collections_azn,
    f.invoice_count,
    f.on_time_deliveries,
    f.total_deliveries,
    f.new_outlets,
    ROUND(f.net_sales_azn / NULLIF(f.sales_target_azn, 0), 4) AS attainment_rate,
    ROUND(f.gross_profit_azn / NULLIF(f.net_sales_azn, 0), 4) AS gross_margin_pct,
    ROUND(f.collections_azn / NULLIF(f.net_sales_azn, 0), 4) AS collection_rate,
    ROUND(f.on_time_deliveries / NULLIF(f.total_deliveries, 0), 4) AS on_time_delivery_rate,
    ROUND(f.net_sales_azn / NULLIF(f.sales_reps, 0), 2) AS sales_per_rep_azn
FROM fact_kpi_sales f
JOIN dim_date d ON d.date_key = f.date_key
JOIN dim_region r ON r.region_key = f.region_key
JOIN dim_channel c ON c.channel_key = f.channel_key
JOIN dim_product p ON p.product_key = f.product_key
JOIN dim_team t ON t.team_key = f.team_key;
