
# Create NIRYAT Scraper with Selenium

niryat_scraper = '''"""
NIRYAT Portal Data Extraction Pipeline
Extracts data from https://niryat.gov.in/ using Selenium
Requires authentication
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
from datetime import datetime
import time
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NIRYATScraper:
    """Scraper for NIRYAT Portal with authentication"""
    
    BASE_URL = "https://niryat.gov.in"
    LOGIN_URL = f"{BASE_URL}/login"
    
    def __init__(self, username: str, password: str, headless: bool = True):
        """
        Initialize scraper with credentials
        
        Args:
            username: NIRYAT portal username
            password: NIRYAT portal password
            headless: Run browser in headless mode
        """
        self.username = username
        self.password = password
        self.driver = self._setup_driver(headless)
    
    def _setup_driver(self, headless: bool) -> webdriver.Chrome:
        """Setup Chrome WebDriver"""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        # Add user agent
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        driver = webdriver.Chrome(options=chrome_options)
        return driver
    
    def login(self) -> bool:
        """
        Login to NIRYAT portal
        
        Returns:
            True if login successful, False otherwise
        """
        try:
            logger.info("Attempting to login to NIRYAT portal")
            self.driver.get(self.LOGIN_URL)
            
            # Wait for login form to load
            wait = WebDriverWait(self.driver, 10)
            
            # Enter username
            username_field = wait.until(
                EC.presence_of_element_located((By.NAME, "username"))
            )
            username_field.send_keys(self.username)
            
            # Enter password
            password_field = self.driver.find_element(By.NAME, "password")
            password_field.send_keys(self.password)
            
            # Handle CAPTCHA if present (manual intervention needed)
            # You may need to implement CAPTCHA solving or manual input
            captcha_field = self.driver.find_element(By.NAME, "captcha")
            logger.warning("CAPTCHA detected - manual entry required")
            captcha_value = input("Enter CAPTCHA value: ")
            captcha_field.send_keys(captcha_value)
            
            # Submit login form
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            
            # Wait for redirect after login
            time.sleep(3)
            
            # Check if login successful
            if "dashboard" in self.driver.current_url or "home" in self.driver.current_url:
                logger.info("Login successful")
                return True
            else:
                logger.error("Login failed")
                return False
                
        except Exception as e:
            logger.error(f"Login error: {e}")
            return False
    
    def extract_export_data(self, filters: dict = None) -> pd.DataFrame:
        """
        Extract export data with optional filters
        
        Args:
            filters: Dictionary with filter parameters
                     {'commodity': 'All', 'country': 'All', 'year': '2024-25'}
        
        Returns:
            DataFrame with export data
        """
        try:
            # Navigate to export data page
            export_url = f"{self.BASE_URL}/exports"
            self.driver.get(export_url)
            
            wait = WebDriverWait(self.driver, 10)
            
            # Apply filters if provided
            if filters:
                self._apply_filters(filters)
            
            # Wait for table to load
            table = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "table.data-table"))
            )
            
            # Extract table data
            html_content = self.driver.page_source
            tables = pd.read_html(html_content)
            
            if tables:
                df = tables[0]
                df['extraction_date'] = datetime.now()
                df['source'] = 'NIRYAT'
                
                logger.info(f"Extracted {len(df)} export records")
                return df
            else:
                logger.warning("No tables found")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error extracting export data: {e}")
            return pd.DataFrame()
    
    def _apply_filters(self, filters: dict):
        """Apply filters to data extraction"""
        try:
            for filter_name, filter_value in filters.items():
                filter_element = self.driver.find_element(By.NAME, filter_name)
                filter_element.send_keys(filter_value)
            
            # Click apply/submit button
            apply_button = self.driver.find_element(By.CSS_SELECTOR, "button.apply-filter")
            apply_button.click()
            
            # Wait for results to load
            time.sleep(2)
            
        except Exception as e:
            logger.warning(f"Error applying filters: {e}")
    
    def extract_state_wise_data(self) -> pd.DataFrame:
        """Extract state-wise export data"""
        try:
            state_url = f"{self.BASE_URL}/india"  # State-wise data URL
            self.driver.get(state_url)
            
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))
            
            html_content = self.driver.page_source
            tables = pd.read_html(html_content)
            
            if tables:
                df = tables[0]
                df['extraction_date'] = datetime.now()
                
                logger.info(f"Extracted {len(df)} state records")
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error extracting state data: {e}")
            return pd.DataFrame()
    
    def download_report(self, report_type: str = "monthly") -> str:
        """
        Download report from NIRYAT portal
        
        Args:
            report_type: Type of report (monthly, yearly, commodity)
        
        Returns:
            Path to downloaded file
        """
        try:
            # Set download directory
            download_dir = os.path.join(os.getcwd(), 'downloads')
            os.makedirs(download_dir, exist_ok=True)
            
            # Navigate to reports page
            reports_url = f"{self.BASE_URL}/reports"
            self.driver.get(reports_url)
            
            # Click download button for specified report type
            download_button = self.driver.find_element(
                By.CSS_SELECTOR, f"button[data-report='{report_type}']"
            )
            download_button.click()
            
            # Wait for download to complete
            time.sleep(5)
            
            # Get latest downloaded file
            files = os.listdir(download_dir)
            if files:
                latest_file = max([os.path.join(download_dir, f) for f in files], 
                                key=os.path.getctime)
                logger.info(f"Downloaded report: {latest_file}")
                return latest_file
            else:
                logger.warning("No file downloaded")
                return ""
                
        except Exception as e:
            logger.error(f"Error downloading report: {e}")
            return ""
    
    def close(self):
        """Close browser"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")


# Usage Example
if __name__ == "__main__":
    # Load credentials from environment variables
    USERNAME = os.getenv('NIRYAT_USERNAME', 'your_username')
    PASSWORD = os.getenv('NIRYAT_PASSWORD', 'your_password')
    
    scraper = NIRYATScraper(username=USERNAME, password=PASSWORD, headless=False)
    
    try:
        # Login
        if scraper.login():
            # Extract export data
            export_df = scraper.extract_export_data()
            if not export_df.empty:
                export_df.to_csv('niryat_exports.csv', index=False)
                print(f"Saved {len(export_df)} export records")
            
            # Extract state-wise data
            state_df = scraper.extract_state_wise_data()
            if not state_df.empty:
                state_df.to_csv('niryat_states.csv', index=False)
                print(f"Saved {len(state_df)} state records")
        else:
            print("Login failed. Cannot proceed with data extraction.")
    
    finally:
        scraper.close()
'''

# Save NIRYAT scraper
with open('niryat_scraper.py', 'w') as f:
    f.write(niryat_scraper)

print("Created: niryat_scraper.py")
