from concurrent.futures import ThreadPoolExecutor, as_completed
from smolagents import tool

from src.models.ram_spec import RAMSpec
from src.scrapers.skroutz_scraper import SkroutzScraper
from src.scrapers.plaisio_scraper import PlaisioScraper
from src.scrapers.eshop_scraper import EshopScraper
from src.scrapers.public_scraper import PublicScraper
from src.utils.logger import logger


@tool
def scrape_ram_prices(ram_type: str, size: str, modules: int, sites: list = None) -> list[dict]:
    """
    Scrapes RAM prices from specified Greek e-commerce sites using Selenium.

    Args:
        ram_type: RAM type (DDR4 or DDR5)
        size: RAM size (16GB or 32GB)
        modules: Number of modules (1 or 2)
        sites: List of site names to scrape. If None, scrapes all sites.
               Valid sites: ['skroutz', 'plaisio', 'eshop', 'public']

    Returns:
        list[dict]: Products with prices, URLs, and shop names
    """
    # Create RAM specification
    try:
        ram_spec = RAMSpec(ram_type=ram_type, size=size, modules=modules)
    except Exception as e:
        logger.error(f"Invalid RAM specification: {e}")
        return []

    # Define available scrapers
    all_scrapers = {
        'skroutz': SkroutzScraper,
        'plaisio': PlaisioScraper,
        'eshop': EshopScraper,
        'public': PublicScraper
    }

    # Determine which sites to scrape
    if sites is None:
        sites = list(all_scrapers.keys())

    # Initialize scrapers
    scrapers_to_run = []
    for site in sites:
        if site in all_scrapers:
            scrapers_to_run.append((site, all_scrapers[site]()))
        else:
            logger.warning(f"Unknown site: {site}")

    if not scrapers_to_run:
        logger.error("No valid scrapers to run")
        return []

    # Scrape in parallel
    all_products = []

    with ThreadPoolExecutor(max_workers=4) as executor:
        # Submit scraping tasks
        future_to_scraper = {
            executor.submit(scraper.scrape, ram_spec): (name, scraper)
            for name, scraper in scrapers_to_run
        }

        # Collect results as they complete
        for future in as_completed(future_to_scraper):
            name, scraper = future_to_scraper[future]
            try:
                products = future.result()
                all_products.extend(products)
                logger.info(f"{name}: Collected {len(products)} products")
            except Exception as e:
                logger.error(f"{name}: Scraping failed: {e}")
            finally:
                # Cleanup scraper
                scraper.cleanup()

    # Convert products to dictionaries for JSON serialization
    return [product.to_dict() for product in all_products]
