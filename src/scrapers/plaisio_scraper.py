from urllib.parse import quote_plus
from bs4 import BeautifulSoup

from src.scrapers.base_scraper import BaseScraper
from src.models.ram_spec import RAMSpec
from src.models.product import Product
from src.utils.logger import logger


class PlaisioScraper(BaseScraper):
    """Scraper for Plaisio.gr"""

    def __init__(self):
        super().__init__("plaisio")

    def build_search_url(self, ram_spec: RAMSpec) -> str:
        """Build Plaisio search URL."""
        query = ram_spec.to_search_query()
        encoded_query = quote_plus(query)
        return self.config['search_url'].format(query=encoded_query)

    def parse_results(self, page_source: str, ram_spec: RAMSpec) -> list[Product]:
        """Parse Plaisio search results."""
        soup = BeautifulSoup(page_source, 'lxml')
        products = []

        # Find product cards
        product_cards = soup.select(self.config['selectors']['product_card'])

        for card in product_cards:
            try:
                # Extract product name
                name_elem = card.select_one(self.config['selectors']['product_name'])
                if not name_elem:
                    continue

                name = name_elem.get_text(strip=True)

                # Check if product matches specification
                if not self.matches_spec(name, ram_spec):
                    continue

                # Extract price
                price_elem = card.select_one(self.config['selectors']['price'])
                if not price_elem:
                    continue

                price_text = price_elem.get_text(strip=True)
                price = self.parse_greek_price(price_text)
                if not price:
                    continue

                # Extract product URL
                link_elem = card.select_one(self.config['selectors']['product_link'])
                url = ""
                if link_elem and link_elem.get('href'):
                    href = link_elem.get('href')
                    url = href if href.startswith('http') else self.config['base_url'] + href

                # Extract availability
                availability = "In Stock"
                avail_elem = card.select_one(self.config['selectors'].get('availability', ''))
                if avail_elem:
                    availability = avail_elem.get_text(strip=True)

                # Create product
                product = Product(
                    name=name,
                    price=price,
                    url=url,
                    shop=self.config['name'],
                    availability=availability,
                    ram_type=ram_spec.ram_type,
                    size=ram_spec.size,
                    modules=ram_spec.modules
                )

                products.append(product)

            except Exception as e:
                logger.warning(f"Plaisio: Error parsing product card: {e}")
                continue

        return products
