
import pandas as pd

# Create logical data models for trade data warehouse

# Define fact and dimension tables for comprehensive trade analytics

logical_models = """
COMPREHENSIVE INDIA TRADE DATA WAREHOUSE - LOGICAL DATA MODEL
================================================================

MODEL 1: TRADE TRANSACTION FACT SCHEMA (Star Schema)
-----------------------------------------------------

FACT TABLE: fact_trade_transaction
- trade_id (PK) - Unique identifier for each trade record
- date_id (FK) - Foreign key to dim_date
- product_id (FK) - Foreign key to dim_product
- country_id (FK) - Foreign key to dim_country
- district_id (FK) - Foreign key to dim_district
- port_id (FK) - Foreign key to dim_port
- trade_type - ENUM('EXPORT', 'IMPORT')
- quantity - Numeric (units traded)
- value_usd - Numeric (value in USD Million)
- value_inr - Numeric (value in INR Crore)
- unit_price_usd - Numeric (calculated)
- growth_mom - Numeric (month-on-month growth %)
- growth_yoy - Numeric (year-on-year growth %)
- data_source - VARCHAR (NIRYAT/TradeStat/etc)
- load_timestamp - Timestamp

DIMENSION TABLES:

dim_date
- date_id (PK)
- full_date
- year
- quarter
- month
- month_name
- week
- day_of_week
- fiscal_year
- fiscal_quarter
- is_holiday
- season

dim_product (HS Code Hierarchy)
- product_id (PK)
- hs_code_2_digit
- hs_code_4_digit
- hs_code_6_digit
- hs_code_8_digit
- chapter_code
- chapter_description
- product_description
- product_category
- product_group
- commodity_board - VARCHAR (Tea/Coffee/Spices/etc)
- is_odop_product - Boolean
- product_classification - VARCHAR (Agricultural/Industrial/Service)

dim_country
- country_id (PK)
- country_name
- country_code_iso2
- country_code_iso3
- region - VARCHAR (Asia/Europe/Americas/etc)
- sub_region
- trade_bloc - VARCHAR (ASEAN/EU/SAFTA/etc)
- fta_status - Boolean (Free Trade Agreement exists)
- fta_name - VARCHAR
- preferential_tariff_rate - Numeric
- gdp_rank
- population
- trade_partner_rank

dim_district (ODOP Integration)
- district_id (PK)
- district_name
- state_id (FK to dim_state)
- state_name
- region - VARCHAR (North/South/East/West/etc)
- odop_product - VARCHAR
- odop_category - VARCHAR (Industrial/Agricultural)
- enterprise_count - Integer
- capital_provided - Numeric
- brands_created - Integer
- is_aspirational_district - Boolean
- is_itda_district - Boolean
- development_index - Numeric

dim_state
- state_id (PK)
- state_name
- state_code
- capital_city
- region
- gdp_rank
- export_contribution_pct - Numeric
- top_export_products - Array/JSON

dim_port
- port_id (PK)
- port_name
- port_code
- port_type - ENUM('Sea', 'Air', 'Land', 'ICD')
- state_id (FK)
- operational_status
- capacity_annual - Numeric
- connectivity_score - Numeric

dim_trade_policy
- policy_id (PK)
- policy_name - VARCHAR (RoDTEP/RoSCTL/Duty Drawback)
- policy_type - ENUM('Export Incentive', 'Import Duty', 'FTA')
- effective_date
- expiry_date
- benefit_percentage - Numeric
- applicable_hs_codes - Array/JSON
- applicable_countries - Array/JSON

dim_industry
- industry_id (PK)
- industry_name
- sector - VARCHAR (Manufacturing/Services/Agriculture)
- subsector
- export_potential_score - Numeric
- fdi_allowed - Boolean
- key_markets - Array/JSON


MODEL 2: IBEF SECTOR INTELLIGENCE SCHEMA
-----------------------------------------

FACT TABLE: fact_sector_performance
- sector_perf_id (PK)
- date_id (FK)
- sector_id (FK)
- state_id (FK)
- market_size_usd - Numeric
- growth_rate_pct - Numeric
- export_value_usd - Numeric
- fdi_inflow_usd - Numeric
- employment_thousands - Numeric
- capacity_utilization_pct - Numeric
- forecast_cagr - Numeric
- data_source - VARCHAR (IBEF report reference)

dim_sector (IBEF)
- sector_id (PK)
- sector_name - VARCHAR (Pharma/Auto/IT/Textile/etc)
- sector_category
- key_players - Array/JSON
- export_contribution_pct - Numeric
- global_rank - Integer
- competitive_advantage - Text


MODEL 3: TARIFF AND COMPLIANCE SCHEMA
--------------------------------------

FACT TABLE: fact_tariff_rates
- tariff_id (PK)
- product_id (FK) - HS Code
- country_id (FK)
- date_id (FK)
- base_duty_rate - Numeric
- preferential_duty_rate - Numeric
- gst_rate - Numeric
- cess_rate - Numeric
- total_duty_rate - Numeric (calculated)
- rodtep_rate - Numeric
- drawback_rate - Numeric
- tariff_type - VARCHAR (MFN/Preferential/etc)

DIMENSION TABLE: dim_sps_tbt_measures
- measure_id (PK)
- measure_type - ENUM('SPS', 'TBT')
- country_id (FK)
- product_id (FK)
- measure_description - Text
- implementation_date
- authority - VARCHAR
- compliance_requirement - Text
- impact_level - ENUM('High', 'Medium', 'Low')


MODEL 4: AGGREGATED KPI SCHEMA (For Dashboard Performance)
----------------------------------------------------------

FACT TABLE: fact_monthly_trade_kpi (Pre-aggregated)
- kpi_id (PK)
- year_month - VARCHAR (YYYY-MM)
- trade_type - ENUM('EXPORT', 'IMPORT')
- product_category
- country_region
- district_name
- total_trade_value_usd - Numeric
- total_trade_value_inr - Numeric
- total_quantity - Numeric
- transaction_count - Integer
- avg_unit_price - Numeric
- growth_mom_pct - Numeric
- growth_yoy_pct - Numeric
- market_share_pct - Numeric
- rank_by_value - Integer
- trade_balance - Numeric (Export - Import)


BRIDGE TABLES (Many-to-Many Relationships)
-------------------------------------------

bridge_product_fta
- product_id (FK)
- country_id (FK)
- fta_name
- preferential_rate
- effective_date

bridge_district_product (ODOP Mapping)
- district_id (FK)
- product_id (FK)
- is_primary_odop - Boolean
- production_capacity - Numeric
- enterprise_count - Integer


DATA QUALITY AND METADATA TABLES
---------------------------------

dim_data_source
- source_id (PK)
- source_name - VARCHAR (NIRYAT/TradeStat/IBEF/ODOP/Indian Trade Portal)
- source_url
- update_frequency - VARCHAR
- data_reliability_score - Numeric (1-10)
- last_updated_date
- coverage_start_date
- coverage_end_date

audit_etl_runs
- run_id (PK)
- pipeline_name
- source_name
- run_start_time
- run_end_time
- records_extracted
- records_loaded
- records_failed
- status - ENUM('Success', 'Failed', 'Partial')
- error_log - Text
"""

print(logical_models)

# Save to file
with open('trade_data_logical_models.txt', 'w') as f:
    f.write(logical_models)

print("\n\nLogical models saved to trade_data_logical_models.txt")
