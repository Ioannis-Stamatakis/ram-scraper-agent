from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class Product:
    """Product information from scraping."""

    name: str
    price: Decimal
    url: str
    shop: str
    availability: str = "Unknown"
    ram_type: Optional[str] = None
    size: Optional[str] = None
    modules: Optional[int] = None
    brand: Optional[str] = None

    @property
    def price_per_gb(self) -> Optional[Decimal]:
        """Calculate price per GB for comparison."""
        if not self.size:
            return None

        try:
            # Extract numeric value from size (e.g., "32GB" -> 32)
            size_gb = int(self.size.replace("GB", "").strip())
            return self.price / Decimal(size_gb)
        except (ValueError, ZeroDivisionError):
            return None

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "name": self.name,
            "price": float(self.price),
            "url": self.url,
            "shop": self.shop,
            "availability": self.availability,
            "ram_type": self.ram_type,
            "size": self.size,
            "modules": self.modules,
            "brand": self.brand,
            "price_per_gb": float(self.price_per_gb) if self.price_per_gb else None
        }

    def __str__(self) -> str:
        """String representation for display."""
        price_per_gb_str = f"(€{self.price_per_gb:.2f}/GB)" if self.price_per_gb else ""
        return f"{self.name} - €{self.price} {price_per_gb_str} @ {self.shop}"
