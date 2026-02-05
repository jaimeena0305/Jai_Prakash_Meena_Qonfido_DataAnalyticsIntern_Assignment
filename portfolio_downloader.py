"""
Portfolio Downloader - Automate downloading monthly portfolio statements from AMC websites
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from datetime import datetime
import time
import os


class PortfolioDownloader:
    """
    Generic portfolio downloader for AMC websites
    Supports Axis MF and can be extended for other AMCs
    """
    
    AMC_CONFIGS = {
        'axis': {
            'name': 'Axis Mutual Fund',
            'url': 'https://www.axismf.com/monthly-portfolio',
            'selectors': {
                'download_section': '//div[contains(@class, "download")]',
                'latest_file': '//a[contains(text(), "Monthly Portfolio") or contains(@href, "Monthly_Portfolio")]',
                'date_filter': None  # Can add if available
            }
        },
        'hdfc': {
            'name': 'HDFC Mutual Fund',
            'url': 'https://www.hdfcfund.com/investor-services/download-forms',
            'selectors': {
                'portfolio_link': '//a[contains(text(), "Portfolio")]',
                'latest_file': '//a[contains(@href, ".xlsx") or contains(@href, ".xls")]'
            }
        },
        # Add more AMCs here
    }
    
    def __init__(self, amc_code='axis', headless=True, download_dir=None):
        """
        Initialize downloader
        
        Args:
            amc_code: AMC identifier (e.g., 'axis', 'hdfc')
            headless: Run browser in headless mode
            download_dir: Directory to save downloads
        """
        self.amc_code = amc_code.lower()
        self.config = self.AMC_CONFIGS.get(self.amc_code)
        
        if not self.config:
            raise ValueError(f"AMC '{amc_code}' not supported. Available: {list(self.AMC_CONFIGS.keys())}")
        
        self.download_dir = download_dir or os.path.join(os.getcwd(), 'downloads')
        os.makedirs(self.download_dir, exist_ok=True)
        
        # Setup Chrome options
        self.chrome_options = Options()
        if headless:
            self.chrome_options.add_argument('--headless')
        self.chrome_options.add_argument('--no-sandbox')
        self.chrome_options.add_argument('--disable-dev-shm-usage')
        
        # Set download preferences
        prefs = {
            'download.default_directory': self.download_dir,
            'download.prompt_for_download': False,
            'download.directory_upgrade': True,
            'safebrowsing.enabled': True
        }
        self.chrome_options.add_experimental_option('prefs', prefs)
        
        self.driver = None
    
    def _init_driver(self):
        """Initialize Chrome WebDriver"""
        try:
            self.driver = webdriver.Chrome(options=self.chrome_options)
            self.driver.implicitly_wait(10)
            return True
        except Exception as e:
            print(f"Error initializing WebDriver: {e}")
            print("Note: Chrome/Chromium and chromedriver must be installed")
            return False
    
    def download_latest_portfolio(self, target_month=None):
        """
        Download the latest monthly portfolio file
        
        Args:
            target_month: Optional target month (format: 'YYYY-MM' or 'December 2025')
        
        Returns:
            Path to downloaded file or None
        """
        if not self._init_driver():
            return None
        
        try:
            print(f"Navigating to {self.config['name']} website...")
            self.driver.get(self.config['url'])
            
            # Wait for page load
            time.sleep(3)
            
            # Find download links
            selectors = self.config['selectors']
            
            # Try to find the portfolio section
            if selectors.get('download_section'):
                try:
                    section = self.driver.find_element(By.XPATH, selectors['download_section'])
                    print("Found portfolio download section")
                except:
                    print("Portfolio section not found, searching entire page...")
            
            # Find latest file link
            links = self.driver.find_elements(By.XPATH, selectors['latest_file'])
            
            if not links:
                print("No portfolio files found!")
                return None
            
            print(f"Found {len(links)} portfolio file(s)")
            
            # If target month specified, filter by date
            target_link = links[0]  # Default to first/latest
            
            if target_month:
                for link in links:
                    link_text = link.text or link.get_attribute('href')
                    if target_month.lower() in link_text.lower():
                        target_link = link
                        break
            
            print(f"Downloading: {target_link.text or target_link.get_attribute('href')}")
            
            # Click download
            target_link.click()
            
            # Wait for download to complete
            print("Waiting for download to complete...")
            time.sleep(5)
            
            # Find downloaded file
            downloaded_file = self._get_latest_file()
            
            if downloaded_file:
                print(f"Download successful: {downloaded_file}")
                return downloaded_file
            else:
                print("Download may have failed - file not found")
                return None
                
        except Exception as e:
            print(f"Error during download: {e}")
            return None
        
        finally:
            if self.driver:
                self.driver.quit()
    
    def _get_latest_file(self):
        """Get the most recently downloaded file"""
        files = [os.path.join(self.download_dir, f) for f in os.listdir(self.download_dir)
                 if f.endswith(('.xlsx', '.xls'))]
        
        if not files:
            return None
        
        latest_file = max(files, key=os.path.getmtime)
        return latest_file
    
    @staticmethod
    def list_supported_amcs():
        """List all supported AMCs"""
        print("Supported AMCs:")
        for code, config in PortfolioDownloader.AMC_CONFIGS.items():
            print(f"  {code}: {config['name']}")
            print(f"     URL: {config['url']}")


def download_and_parse(amc_code='axis', target_month=None, output_csv='consolidated_portfolio.csv'):
    """
    Complete workflow: Download + Parse + Export
    
    Args:
        amc_code: AMC identifier
        target_month: Target month (optional)
        output_csv: Output CSV filename
    """
    # Step 1: Download
    downloader = PortfolioDownloader(amc_code=amc_code)
    excel_file = downloader.download_latest_portfolio(target_month=target_month)
    
    if not excel_file:
        print("Download failed. Exiting.")
        return None
    
    # Step 2: Parse
    from portfolio_parser import PortfolioParser
    
    print(f"\nParsing {excel_file}...")
    parser = PortfolioParser(excel_file)
    df = parser.export_to_csv(output_path=output_csv)
    
    print(f"\n✓ Complete! Portfolio consolidated to {output_csv}")
    return df


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Download AMC portfolio statements')
    parser.add_argument('--amc', default='axis', help='AMC code (default: axis)')
    parser.add_argument('--month', help='Target month (e.g., "December 2025")')
    parser.add_argument('--list', action='store_true', help='List supported AMCs')
    parser.add_argument('--download-only', action='store_true', help='Only download, do not parse')
    parser.add_argument('--output', default='consolidated_portfolio.csv', help='Output CSV file')
    
    args = parser.parse_args()
    
    if args.list:
        PortfolioDownloader.list_supported_amcs()
    elif args.download_only:
        downloader = PortfolioDownloader(amc_code=args.amc)
        downloader.download_latest_portfolio(target_month=args.month)
    else:
        download_and_parse(amc_code=args.amc, target_month=args.month, output_csv=args.output)
