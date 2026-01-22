import os
from pathlib import Path
from typing import Any
import yaml
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:
    """Application settings and configuration."""

    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.rate_limit_calls = int(os.getenv("RATE_LIMIT_CALLS", "5"))
        self.rate_limit_period = int(os.getenv("RATE_LIMIT_PERIOD", "60"))

        # Load site configurations
        self.sites_config = self._load_sites_config()

    def _load_sites_config(self) -> dict[str, Any]:
        """Load site-specific configurations from YAML."""
        config_path = Path(__file__).parent / "sites.yaml"

        if not config_path.exists():
            return {}

        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def get_site_config(self, site_name: str) -> dict[str, Any]:
        """Get configuration for a specific site."""
        return self.sites_config.get("sites", {}).get(site_name, {})

    def validate(self) -> bool:
        """Validate that all required settings are present."""
        if not self.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in environment variables. "
                "Please create a .env file with your API key."
            )
        return True


# Global settings instance
settings = Settings()
