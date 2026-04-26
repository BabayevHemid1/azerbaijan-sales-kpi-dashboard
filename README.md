# Azerbaijan FMCG KPI Monitoring Project

This project is an English starter pack for a KPI system tailored to an Azerbaijan-based FMCG distributor, retail chain, or sales organization.

## Stack

- Python: `numpy`, `pandas`, `seaborn`, `matplotlib`
- Live dashboard: `streamlit`
- Reporting: Power BI
- Database: Oracle SQL

## Business Scope

The example is designed for organizations operating across:

- Baku
- Ganja
- Sumqayit
- Lankaran
- Mingachevir
- Nakhchivan

The sample KPI system focuses on:

- Net sales
- Gross margin
- Target achievement
- Collection rate
- On-time delivery
- Outlet coverage
- Sales productivity

## Project Structure

- `data/azerbaijan_kpi_sample.csv`: sample monthly KPI-ready fact data
- `python/generate_sample_data.py`: reproducible sample data generator
- `python/kpi_analysis.py`: analysis and visualization workflow
- `app.py`: live Streamlit dashboard with filters
- `sql/oracle_kpi_schema.sql`: Oracle tables for a KPI warehouse layer
- `sql/oracle_kpi_queries.sql`: KPI calculations and reporting queries
- `powerbi/powerbi_model_guide.md`: Power BI data model and dashboard design

## How To Run

1. Install packages:

```bash
pip install -r requirements.txt
```

2. Run the Python analysis:

```bash
python python/kpi_analysis.py
```

3. Review generated chart files under:

- `output/charts/`

## Live Dashboard

To open the KPI dashboard in the browser:

```bash
streamlit run app.py
```

Then Streamlit will usually open:

- `http://localhost:8501`

## Windows Quick Start

If you use Visual Studio Code on Windows:

1. Run `install_dependencies.bat`
2. Run `run_live_dashboard.bat` for the live dashboard
3. Or run `run_kpi_analysis.bat` for the standard KPI script

Features:

- Filter by region, city, channel, and product category
- Live KPI cards
- Trend chart for sales vs target
- City-based attainment chart
- Collection vs margin comparison
- Region productivity comparison

## Recommended Power BI Model

- Fact table: monthly KPI fact
- Dimensions: date, region, city, channel, product category, sales team
- Measures: attainment rate, margin %, collection %, delivery %, productivity per rep

## Suggested Real-World Extension

- Replace sample CSV with Oracle table extracts
- Connect Power BI directly to Oracle views
- Add branch-level and manager-level security
- Add quarterly target planning and variance analysis
