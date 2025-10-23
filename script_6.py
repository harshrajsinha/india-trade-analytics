
# Create Data Transformation Module

data_transformer = '''"""
Data Transformation Module
Cleans, standardizes, and enriches trade data from multiple sources
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TradeDataTransformer:
    """Transform and standardize trade data from multiple sources"""
    
    # Country name standardization mapping
    COUNTRY_MAPPING = {
        'USA': 'United States',
        'US': 'United States',
        'UK': 'United Kingdom',
        'UAE': 'United Arab Emirates',
        # Add more mappings as needed
    }
    
    # ISO3 country codes
    ISO3_CODES = {
        'United States': 'USA',
        'United Kingdom': 'GBR',
        'United Arab Emirates': 'ARE',
        'China': 'CHN',
        'India': 'IND',
        # Add more codes
    }
    
    def __init__(self):
        self.exchange_rates = self._load_exchange_rates()
    
    def _load_exchange_rates(self) -> Dict[str, float]:
        """Load currency exchange rates"""
        # In production, fetch from API (e.g., exchangerate-api.com)
        return {
            'INR_TO_USD': 0.012,  # Example rate
            'USD_TO_INR': 83.0
        }
    
    def standardize_country_names(self, df: pd.DataFrame, country_col: str = 'country') -> pd.DataFrame:
        """
        Standardize country names across datasets
        
        Args:
            df: DataFrame with country column
            country_col: Name of country column
        
        Returns:
            DataFrame with standardized country names
        """
        df = df.copy()
        
        # Apply mapping
        df[country_col] = df[country_col].replace(self.COUNTRY_MAPPING)
        
        # Add ISO3 codes
        df['country_iso3'] = df[country_col].map(self.ISO3_CODES)
        
        # Flag unmapped countries
        unmapped = df[df['country_iso3'].isna()][country_col].unique()
        if len(unmapped) > 0:
            logger.warning(f"Unmapped countries: {unmapped}")
        
        logger.info(f"Standardized {len(df)} country records")
        return df
    
    def standardize_hs_codes(self, df: pd.DataFrame, hs_col: str = 'hs_code') -> pd.DataFrame:
        """
        Standardize HS codes (add leading zeros, validate format)
        
        Args:
            df: DataFrame with HS code column
            hs_col: Name of HS code column
        
        Returns:
            DataFrame with standardized HS codes
        """
        df = df.copy()
        
        # Convert to string and remove spaces
        df[hs_col] = df[hs_col].astype(str).str.strip()
        
        # Add leading zeros to make consistent length
        df['hs_code_2digit'] = df[hs_col].str[:2].str.zfill(2)
        df['hs_code_4digit'] = df[hs_col].str[:4].str.zfill(4)
        df['hs_code_6digit'] = df[hs_col].str[:6].str.zfill(6)
        
        # Validate HS codes (basic check - should be numeric)
        invalid = df[~df[hs_col].str.isnumeric()]
        if len(invalid) > 0:
            logger.warning(f"Found {len(invalid)} invalid HS codes")
        
        logger.info(f"Standardized {len(df)} HS code records")
        return df
    
    def convert_currency(self, df: pd.DataFrame, value_col: str, 
                        from_currency: str, to_currency: str) -> pd.DataFrame:
        """
        Convert currency values
        
        Args:
            df: DataFrame with value column
            value_col: Name of value column
            from_currency: Source currency (INR/USD)
            to_currency: Target currency (INR/USD)
        
        Returns:
            DataFrame with converted values
        """
        df = df.copy()
        
        rate_key = f"{from_currency}_TO_{to_currency}"
        rate = self.exchange_rates.get(rate_key, 1.0)
        
        new_col = f"{value_col}_{to_currency.lower()}"
        df[new_col] = df[value_col] * rate
        
        logger.info(f"Converted {len(df)} values from {from_currency} to {to_currency}")
        return df
    
    def calculate_growth_rates(self, df: pd.DataFrame, value_col: str, 
                              date_col: str, group_cols: List[str] = None) -> pd.DataFrame:
        """
        Calculate month-on-month and year-on-year growth rates
        
        Args:
            df: DataFrame with time series data
            value_col: Name of value column
            date_col: Name of date column
            group_cols: Columns to group by (e.g., ['country', 'commodity'])
        
        Returns:
            DataFrame with growth rate columns
        """
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col)
        
        if group_cols:
            # Calculate growth within groups
            df['growth_mom'] = df.groupby(group_cols)[value_col].pct_change() * 100
            df['growth_yoy'] = df.groupby(group_cols)[value_col].pct_change(periods=12) * 100
        else:
            # Calculate overall growth
            df['growth_mom'] = df[value_col].pct_change() * 100
            df['growth_yoy'] = df[value_col].pct_change(periods=12) * 100
        
        logger.info(f"Calculated growth rates for {len(df)} records")
        return df
    
    def clean_numeric_columns(self, df: pd.DataFrame, numeric_cols: List[str]) -> pd.DataFrame:
        """
        Clean numeric columns (handle nulls, outliers)
        
        Args:
            df: DataFrame
            numeric_cols: List of numeric column names
        
        Returns:
            Cleaned DataFrame
        """
        df = df.copy()
        
        for col in numeric_cols:
            # Convert to numeric, coercing errors
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Fill nulls with 0 or median (depending on use case)
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            
            # Handle outliers using IQR method
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            # Cap outliers
            df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
        
        logger.info(f"Cleaned {len(numeric_cols)} numeric columns")
        return df
    
    def enrich_with_temporal_dimensions(self, df: pd.DataFrame, date_col: str) -> pd.DataFrame:
        """
        Add temporal dimension columns (year, month, quarter, fiscal year)
        
        Args:
            df: DataFrame with date column
            date_col: Name of date column
        
        Returns:
            DataFrame with temporal dimensions
        """
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        
        df['year'] = df[date_col].dt.year
        df['month'] = df[date_col].dt.month
        df['quarter'] = df[date_col].dt.quarter
        df['month_name'] = df[date_col].dt.month_name()
        df['day_of_week'] = df[date_col].dt.day_name()
        
        # Calculate fiscal year (India: April to March)
        df['fiscal_year'] = df[date_col].apply(
            lambda x: x.year if x.month < 4 else x.year + 1
        )
        
        logger.info(f"Added temporal dimensions to {len(df)} records")
        return df
    
    def deduplicate(self, df: pd.DataFrame, subset_cols: List[str] = None) -> pd.DataFrame:
        """
        Remove duplicate records
        
        Args:
            df: DataFrame
            subset_cols: Columns to consider for identifying duplicates
        
        Returns:
            Deduplicated DataFrame
        """
        initial_count = len(df)
        df = df.drop_duplicates(subset=subset_cols, keep='first')
        final_count = len(df)
        
        removed = initial_count - final_count
        if removed > 0:
            logger.warning(f"Removed {removed} duplicate records")
        
        return df
    
    def integrate_sources(self, tradestat_df: pd.DataFrame, 
                         niryat_df: pd.DataFrame) -> pd.DataFrame:
        """
        Integrate data from TradeStat and NIRYAT sources
        
        Args:
            tradestat_df: Data from TradeStat
            niryat_df: Data from NIRYAT
        
        Returns:
            Integrated DataFrame
        """
        # Standardize column names
        tradestat_df = tradestat_df.rename(columns={
            'commodity': 'product_name',
            'value': 'trade_value_usd'
        })
        
        niryat_df = niryat_df.rename(columns={
            'commodity_group': 'product_name',
            'export_value_usd': 'trade_value_usd'
        })
        
        # Merge on common keys
        integrated_df = pd.merge(
            tradestat_df,
            niryat_df,
            on=['year_month', 'product_name', 'country'],
            how='outer',
            suffixes=('_tradestat', '_niryat')
        )
        
        # Reconcile differences (use average if both sources have data)
        integrated_df['trade_value_usd'] = integrated_df[[
            'trade_value_usd_tradestat', 
            'trade_value_usd_niryat'
        ]].mean(axis=1, skipna=True)
        
        logger.info(f"Integrated data: {len(integrated_df)} records")
        return integrated_df


# Usage Example
if __name__ == "__main__":
    transformer = TradeDataTransformer()
    
    # Load sample data
    tradestat_df = pd.read_csv('tradestat_commodities.csv')
    
    # Apply transformations
    tradestat_df = transformer.standardize_country_names(tradestat_df, 'country')
    tradestat_df = transformer.standardize_hs_codes(tradestat_df, 'hs_code')
    tradestat_df = transformer.convert_currency(tradestat_df, 'value', 'USD', 'INR')
    tradestat_df = transformer.enrich_with_temporal_dimensions(tradestat_df, 'date')
    tradestat_df = transformer.calculate_growth_rates(tradestat_df, 'value', 'date', ['country', 'hs_code'])
    tradestat_df = transformer.deduplicate(tradestat_df, ['date', 'country', 'hs_code'])
    
    # Save transformed data
    tradestat_df.to_csv('transformed_trade_data.csv', index=False)
    print(f"Transformed and saved {len(tradestat_df)} records")
'''

# Save transformer
with open('data_transformer.py', 'w') as f:
    f.write(data_transformer)

print("Created: data_transformer.py")
