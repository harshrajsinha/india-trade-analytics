
# Create requirements.txt and README

requirements = '''# India Trade Analytics Dashboard - Requirements

# Web Scraping
requests==2.31.0
beautifulsoup4==4.12.2
selenium==4.15.2
lxml==4.9.3
webdriver-manager==4.0.1

# Data Processing
pandas==2.1.3
numpy==1.26.2
pyarrow==14.0.1

# PDF Processing
PyPDF2==3.0.1
pdfplumber==0.10.3
tabula-py==2.8.2

# Database
SQLAlchemy==2.0.23
psycopg2-binary==2.9.9
pymysql==1.1.0

# Dashboard
streamlit==1.29.0
plotly==5.18.0
folium==0.15.0
streamlit-folium==0.15.1

# Utilities
python-dotenv==1.0.0
loguru==0.7.2
pydantic==2.5.2
openpyxl==3.1.2

# Scheduling (Optional)
schedule==1.2.0
APScheduler==3.10.4

# Development
pytest==7.4.3
black==23.12.0
flake8==6.1.0
'''

readme = '''# India Trade Analytics Dashboard

Comprehensive analytics platform for India's domestic and international trade data.

## Overview

This project extracts, transforms, and visualizes trade data from 5 major Indian government portals:

1. **NIRYAT** - National Export Import Record for Yearly Analysis of Trade
2. **ODOP** - One District One Product
3. **Indian Trade Portal** - Tariffs, FTAs, and Trade Agreements
4. **TradeStat Commerce** - Detailed Export/Import Statistics
5. **IBEF** - India Brand Equity Foundation

## Features

### Data Extraction Pipelines
- ✅ Automated web scraping for TradeStat (HTTP + BeautifulSoup)
- ✅ Selenium-based scraping for NIRYAT (requires authentication)
- ✅ Indian Trade Portal tariff and HS code extraction
- ✅ ODOP district-product mapping
- ✅ IBEF sector reports and statistics

### Data Transformation
- ✅ Country name standardization (ISO3 codes)
- ✅ HS code validation and hierarchy
- ✅ Currency conversion (INR ↔ USD)
- ✅ Growth rate calculations (MoM, YoY)
- ✅ Data quality checks and deduplication
- ✅ Multi-source data integration

### Interactive Dashboard
- 📊 Executive Overview (KPIs, trends, maps)
- 📦 Commodity Analysis (HS code level insights)
- 🌍 Country & Regional Analysis
- 🏭 District & ODOP Insights
- 💼 Sector Intelligence (IBEF)
- 🧮 Tariff & Compliance Navigator
- 🔮 Trend Analysis & Forecasting

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   DATA SOURCES                           │
├────────────┬────────────┬────────────┬────────┬─────────┤
│  NIRYAT    │  TradeStat │    ITP     │  ODOP  │  IBEF   │
└─────┬──────┴──────┬─────┴──────┬─────┴────┬───┴────┬────┘
      │             │            │          │        │
      └─────────────┴────────────┴──────────┴────────┘
                            │
                    ┌───────▼────────┐
                    │  BRONZE LAYER   │
                    │  (Raw Data)     │
                    └───────┬────────┘
                            │
                    ┌───────▼────────┐
                    │  SILVER LAYER   │
                    │  (Cleaned &     │
                    │   Standardized) │
                    └───────┬────────┘
                            │
                    ┌───────▼────────┐
                    │   GOLD LAYER    │
                    │  (Aggregated    │
                    │     KPIs)       │
                    └───────┬────────┘
                            │
                    ┌───────▼────────┐
                    │   STREAMLIT     │
                    │   DASHBOARD     │
                    └─────────────────┘
```

## Installation

### 1. Clone Repository
```bash
git clone https://github.com/your-repo/india-trade-analytics.git
cd india-trade-analytics
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install ChromeDriver (for Selenium)
```bash
# Using webdriver-manager (automatic)
# Or download manually from https://chromedriver.chromium.org/
```

### 5. Setup Environment Variables
Create a `.env` file:
```
NIRYAT_USERNAME=your_username
NIRYAT_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trade_analytics
DB_USER=postgres
DB_PASSWORD=your_db_password
```

## Usage

### Run Data Extraction Pipelines

#### TradeStat Scraper
```bash
python tradestat_scraper.py
```

#### NIRYAT Scraper
```bash
python niryat_scraper.py
```

### Transform Data
```bash
python data_transformer.py
```

### Launch Dashboard
```bash
streamlit run streamlit_app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## Project Structure

```
india-trade-analytics/
│
├── data/                          # Data storage
│   ├── raw/                       # Raw extracted data
│   ├── processed/                 # Transformed data
│   └── warehouse/                 # Final warehouse tables
│
├── scrapers/                      # Data extraction scripts
│   ├── tradestat_scraper.py
│   ├── niryat_scraper.py
│   ├── itp_scraper.py
│   ├── odop_scraper.py
│   └── ibef_scraper.py
│
├── transformers/                  # Data transformation
│   └── data_transformer.py
│
├── models/                        # Data models
│   ├── fact_trade.py
│   ├── dim_product.py
│   └── dim_country.py
│
├── dashboard/                     # Streamlit app
│   ├── streamlit_app.py
│   ├── pages/
│   │   ├── 1_Executive_Overview.py
│   │   ├── 2_Commodity_Analysis.py
│   │   ├── 3_Country_Analysis.py
│   │   └── 4_ODOP_Insights.py
│   └── utils/
│       ├── charts.py
│       └── data_loader.py
│
├── docs/                          # Documentation
│   ├── logical_models.txt
│   ├── etl_architecture.txt
│   └── dashboard_kpis.txt
│
├── tests/                         # Unit tests
│   ├── test_scrapers.py
│   └── test_transformers.py
│
├── requirements.txt               # Python dependencies
├── .env                           # Environment variables
├── .gitignore
└── README.md
```

## Data Models

The project implements a **Star Schema** with the following key tables:

### Fact Tables
- `fact_trade_transaction` - Core trade transactions
- `fact_sector_performance` - IBEF sector metrics
- `fact_tariff_rates` - Tariff and duty information
- `fact_monthly_trade_kpi` - Pre-aggregated KPIs

### Dimension Tables
- `dim_date` - Temporal dimensions
- `dim_product` - HS code hierarchy
- `dim_country` - Country metadata
- `dim_district` - ODOP district information
- `dim_state` - State profiles
- `dim_port` - Port information
- `dim_industry` - Industry sectors

See `logical_models.txt` for complete schema.

## Dashboard KPIs

### Executive Overview
- Total Trade Value
- Trade Balance (Surplus/Deficit)
- Export Growth Rate
- Top Export Commodities & Partners

### Commodity Analysis
- HS Code level export/import trends
- Unit price trends
- Market concentration index
- Seasonal patterns

### Country Analysis
- Trade volume by country
- FTA utilization rates
- Tariff comparisons
- Trade growth matrix

### ODOP Insights
- District-wise export performance
- ODOP product export trends
- Enterprise count vs export value
- State-wise ODOP performance

See `dashboard_kpi_specifications.txt` for complete list.

## Scheduling

To run pipelines automatically:

```python
# Using APScheduler
from apscheduler.schedulers.blocking import BlockingScheduler

scheduler = BlockingScheduler()

# Run TradeStat scraper monthly
scheduler.add_job(run_tradestat_pipeline, 'cron', day=5, hour=2)

# Run NIRYAT scraper monthly
scheduler.add_job(run_niryat_pipeline, 'cron', day=7, hour=3)

scheduler.start()
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Create Pull Request

## Data Sources & Acknowledgments

- **NIRYAT Portal** - Ministry of Commerce and Industry, Government of India
- **TradeStat** - Department of Commerce, Government of India
- **Indian Trade Portal** - FIEO (Federation of Indian Export Organisations)
- **ODOP** - Department for Promotion of Industry and Internal Trade
- **IBEF** - India Brand Equity Foundation

## License

MIT License - See LICENSE file for details

## Contact

For questions or support, please contact:
- Email: your.email@example.com
- GitHub Issues: https://github.com/your-repo/india-trade-analytics/issues

## Disclaimer

This tool is for educational and analytical purposes only. Users are responsible for complying with the terms of service of each data source. Trade decisions should be made with proper due diligence and professional advice.
'''

# Save files
with open('requirements.txt', 'w') as f:
    f.write(requirements)

with open('README.md', 'w') as f:
    f.write(readme)

print("Created: requirements.txt")
print("Created: README.md")
print("\n✅ All code templates and documentation generated successfully!")
