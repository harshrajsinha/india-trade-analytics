
# Create Python code templates for ETL pipelines

# 1. TradeStat Scraper Template
tradestat_scraper = '''"""
TradeStat Data Extraction Pipeline
Extracts trade data from https://tradestat.commerce.gov.in/
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import time
from typing import Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TradeStatScraper:
    """Scraper for TradeStat Commerce Portal"""
    
    BASE_URL = "https://tradestat.commerce.gov.in"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_commodity_export_data(self, year: str, hs_level: int = 2) -> pd.DataFrame:
        """
        Extract commodity-wise export data
        
        Args:
            year: Year in format "2024-2025"
            hs_level: HS code level (2, 4, 6, or 8 digit)
        
        Returns:
            DataFrame with commodity export data
        """
        url = f"{self.BASE_URL}/eidb/chapter_wise_all_commodities_export"
        
        payload = {
            'year': year,
            'hs_level': hs_level,
            'values_in': 'US $ Million'
        }
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            
            # Parse HTML table
            soup = BeautifulSoup(response.content, 'html.parser')
            tables = soup.find_all('table')
            
            if tables:
                df = pd.read_html(str(tables[0]))[0]
                df['year'] = year
                df['extraction_date'] = datetime.now()
                df['source'] = 'TradeStat'
                
                logger.info(f"Extracted {len(df)} commodity records for {year}")
                return df
            else:
                logger.warning(f"No tables found for {year}")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error extracting commodity data: {e}")
            return pd.DataFrame()
    
    def get_country_wise_data(self, year: str, trade_type: str = 'EXPORT') -> pd.DataFrame:
        """
        Extract country-wise trade data
        
        Args:
            year: Year in format "2024-2025"
            trade_type: 'EXPORT', 'IMPORT', or 'TOTAL'
        
        Returns:
            DataFrame with country-wise data
        """
        endpoint_map = {
            'EXPORT': '/eidb/country_wise_export',
            'IMPORT': '/eidb/country_wise_import',
            'TOTAL': '/eidb/country_wise_ttrade'
        }
        
        url = f"{self.BASE_URL}{endpoint_map[trade_type]}"
        
        payload = {
            'year': year,
            'values_in': 'US $ Million'
        }
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            tables = soup.find_all('table')
            
            if tables:
                df = pd.read_html(str(tables[0]))[0]
                df['year'] = year
                df['trade_type'] = trade_type
                df['extraction_date'] = datetime.now()
                
                logger.info(f"Extracted {len(df)} country records for {year}")
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error extracting country data: {e}")
            return pd.DataFrame()
    
    def extract_all_years(self, start_year: int = 2020, end_year: int = 2025) -> Dict[str, pd.DataFrame]:
        """
        Extract data for multiple years
        
        Returns:
            Dictionary with dataframes for commodities and countries
        """
        years = [f"{y}-{y+1}" for y in range(start_year, end_year)]
        
        commodity_dfs = []
        country_dfs = []
        
        for year in years:
            logger.info(f"Processing year: {year}")
            
            # Extract commodity data
            commodity_df = self.get_commodity_export_data(year, hs_level=2)
            if not commodity_df.empty:
                commodity_dfs.append(commodity_df)
            
            # Extract country data
            country_df = self.get_country_wise_data(year, trade_type='EXPORT')
            if not country_df.empty:
                country_dfs.append(country_df)
            
            # Be polite - wait between requests
            time.sleep(2)
        
        return {
            'commodities': pd.concat(commodity_dfs, ignore_index=True) if commodity_dfs else pd.DataFrame(),
            'countries': pd.concat(country_dfs, ignore_index=True) if country_dfs else pd.DataFrame()
        }


# Usage Example
if __name__ == "__main__":
    scraper = TradeStatScraper()
    
    # Extract data for recent years
    data = scraper.extract_all_years(start_year=2023, end_year=2025)
    
    # Save to CSV
    if not data['commodities'].empty:
        data['commodities'].to_csv('tradestat_commodities.csv', index=False)
        print(f"Saved {len(data['commodities'])} commodity records")
    
    if not data['countries'].empty:
        data['countries'].to_csv('tradestat_countries.csv', index=False)
        print(f"Saved {len(data['countries'])} country records")
'''

# Save TradeStat scraper
with open('tradestat_scraper.py', 'w') as f:
    f.write(tradestat_scraper)

print("Created: tradestat_scraper.py")
