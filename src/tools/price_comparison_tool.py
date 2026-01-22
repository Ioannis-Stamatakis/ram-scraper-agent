from smolagents import tool
from decimal import Decimal


@tool
def compare_prices(products: list[dict], top_n: int = 5) -> dict:
    """
    Analyzes scraped products and ranks by best value.

    Args:
        products: List of product dictionaries with price, name, shop, url
        top_n: Number of top deals to return (default 5)

    Returns:
        dict: Analysis with top deals sorted by price per GB
    """
    if not products:
        return {
            "total_products": 0,
            "top_deals": [],
            "message": "No products found"
        }

    # Filter valid products with price_per_gb
    valid_products = [
        p for p in products
        if p.get('price_per_gb') is not None and p.get('price_per_gb') > 0
    ]

    if not valid_products:
        return {
            "total_products": len(products),
            "top_deals": [],
            "message": "No valid products with pricing information"
        }

    # Sort by price per GB (best value first)
    sorted_products = sorted(
        valid_products,
        key=lambda p: p['price_per_gb']
    )

    # Get top N deals
    top_deals = sorted_products[:top_n]

    # Group by shop for statistics
    shops = {}
    for product in valid_products:
        shop = product['shop']
        if shop not in shops:
            shops[shop] = []
        shops[shop].append(product)

    shop_stats = {
        shop: len(items)
        for shop, items in shops.items()
    }

    # Calculate price range
    prices = [p['price'] for p in valid_products]
    price_range = {
        'min': min(prices),
        'max': max(prices),
        'avg': sum(prices) / len(prices)
    }

    return {
        "total_products": len(valid_products),
        "top_deals": top_deals,
        "shop_stats": shop_stats,
        "price_range": price_range,
        "message": f"Found {len(valid_products)} products across {len(shops)} shops"
    }
