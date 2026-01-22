import re
from abc import ABC, abstractmethod
from decimal import Decimal, InvalidOperation
from typing import Optional
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from src.models.ram_spec import RAMSpec
from src.models.product import Product
from src.utils.logger import logger
from src.utils.rate_limiter import rate_limited, add_random_delay
from config.settings import settings


class BaseScraper(ABC):
    """Abstract base class for site-specific scrapers."""

    def __init__(self, site_name: str):
        self.site_name = site_name
        self.config = settings.get_site_config(site_name)
        self.driver: Optional[webdriver.Chrome] = None

    def _setup_driver(self) -> webdriver.Chrome:
        """Setup Selenium Chrome WebDriver with headless configuration."""
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--lang=el-GR')
        options.add_argument('--accept-language=el-GR,el,en-US,en')
        options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        try:
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            driver.set_page_load_timeout(self.config.get('timeout', 10))
            return driver
        except Exception as e:
            logger.error(f"Failed to setup Chrome WebDriver: {e}")
            raise

    @abstractmethod
    def build_search_url(self, ram_spec: RAMSpec) -> str:
        """Build search URL for the specific site."""
        pass

    @abstractmethod
    def parse_results(self, page_source: str, ram_spec: RAMSpec) -> list[Product]:
        """Parse search results from page source."""
        pass

    def parse_greek_price(self, price_str: str) -> Optional[Decimal]:
        """
        Parse Greek price format: '45,99 €' or '45.99 €' -> 45.99

        Args:
            price_str: Price string to parse

        Returns:
            Decimal price or None if parsing fails
        """
        try:
            # Remove currency symbols and whitespace
            price_str = price_str.replace('€', '').replace('\u20ac', '').strip()

            # Handle Greek number format (comma as decimal separator)
            # First remove thousands separators (dots)
            price_str = price_str.replace('.', '', price_str.count('.') - 1 if '.' in price_str and ',' in price_str else price_str.count('.'))

            # Replace comma with dot for decimal point
            price_str = price_str.replace(',', '.')

            # Extract only digits and decimal point
            price_str = re.sub(r'[^\d.]', '', price_str)

            return Decimal(price_str)
        except (InvalidOperation, ValueError) as e:
            logger.warning(f"Failed to parse price '{price_str}': {e}")
            return None

    def matches_spec(self, product_name: str, ram_spec: RAMSpec) -> bool:
        """
        Check if product matches the requested specification.

        Args:
            product_name: Product name to check
            ram_spec: Requested RAM specification

        Returns:
            True if product matches specification
        """
        name_upper = product_name.upper()

        # Check RAM type
        if ram_spec.ram_type not in name_upper:
            return False

        # Check size
        size_pattern = ram_spec.size.replace('GB', r'\s*GB')
        if not re.search(size_pattern, name_upper):
            return False

        # For kits (2 modules), look for indicators like "2x16GB" or "kit"
        if ram_spec.modules == 2:
            kit_patterns = [
                r'2\s*[xX×]\s*\d+\s*GB',  # 2x16GB, 2X16GB, etc.
                r'KIT',
                r'\(\s*2\s*[xX×]\s*\d+\s*GB\s*\)',  # (2x16GB)
            ]
            if not any(re.search(pattern, name_upper) for pattern in kit_patterns):
                # If no kit indicator and looking for kit, might not match
                # But we'll be lenient here
                pass

        return True

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    @rate_limited()
    @add_random_delay(min_seconds=2.0, max_seconds=4.0)
    def scrape(self, ram_spec: RAMSpec) -> list[Product]:
        """
        Scrape products matching the RAM specification.

        Args:
            ram_spec: RAM specification to search for

        Returns:
            List of matching products
        """
        products = []

        try:
            # Setup driver if not already done
            if not self.driver:
                self.driver = self._setup_driver()

            # Build search URL
            search_url = self.build_search_url(ram_spec)
            logger.info(f"Scraping {self.site_name}: {search_url}")

            # Load page
            self.driver.get(search_url)

            # Wait for page to load (wait for product cards)
            wait = WebDriverWait(self.driver, 10)

            # Get page source
            page_source = self.driver.page_source

            # Parse results
            products = self.parse_results(page_source, ram_spec)

            logger.info(f"{self.site_name}: Found {len(products)} products")

        except TimeoutException:
            logger.warning(f"{self.site_name}: Page load timeout")
        except WebDriverException as e:
            logger.error(f"{self.site_name}: WebDriver error: {e}")
        except Exception as e:
            logger.error(f"{self.site_name}: Scraping error: {e}")

        return products

    def cleanup(self):
        """Close and cleanup WebDriver."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                logger.warning(f"Error closing driver: {e}")
            finally:
                self.driver = None

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()
