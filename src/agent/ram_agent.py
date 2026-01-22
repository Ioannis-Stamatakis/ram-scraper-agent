import os
from smolagents import CodeAgent, LiteLLMModel

from src.tools.validation_tool import validate_ram_specs
from src.tools.scraper_tool import scrape_ram_prices
from src.tools.price_comparison_tool import compare_prices
from src.agent.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from config.settings import settings
from src.utils.logger import logger


class RAMPriceAgent:
    """AI agent for finding best RAM prices."""

    def __init__(self):
        # Validate settings
        settings.validate()

        # Set API key in environment
        os.environ['GEMINI_API_KEY'] = settings.gemini_api_key

        # Initialize LiteLLM model with Gemini Flash
        self.model = LiteLLMModel(
            model_id="gemini/gemini-2.0-flash-exp",
            temperature=0.1
        )

        # Initialize CodeAgent with tools
        self.agent = CodeAgent(
            tools=[validate_ram_specs, scrape_ram_prices, compare_prices],
            model=self.model,
            additional_authorized_imports=['selenium', 'bs4', 'lxml', 'decimal'],
            max_steps=15,
            verbosity_level=1
        )

        logger.info("RAM Price Agent initialized successfully")

    def search_prices(self, ram_type: str, size: str, modules: int) -> dict:
        """
        Search for RAM prices across Greek e-commerce sites.

        Args:
            ram_type: RAM type (DDR4 or DDR5)
            size: RAM size (16GB or 32GB)
            modules: Number of modules (1 or 2)

        Returns:
            dict: Search results with top deals
        """
        try:
            # Format user prompt
            module_text = "module" if modules == 1 else "modules/kit"
            user_prompt = USER_PROMPT_TEMPLATE.format(
                ram_type=ram_type,
                size=size,
                modules=modules,
                module_text=module_text
            )

            logger.info(f"Starting search: {ram_type} {size} ({modules} modules)")

            # Run agent
            result = self.agent.run(user_prompt)

            return {
                "success": True,
                "result": result
            }

        except Exception as e:
            logger.error(f"Agent error: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def interactive_search(self):
        """Run interactive search session."""
        print("\n" + "=" * 60)
        print("🔍 RAM Price Finder - Interactive Mode")
        print("=" * 60)

        # Get user input
        print("\nPlease specify the RAM you're looking for:")

        ram_type = input("RAM Type (DDR4/DDR5): ").strip().upper()
        size = input("Size (16GB/32GB): ").strip().upper()
        modules_input = input("Modules (1 for single, 2 for kit): ").strip()

        try:
            modules = int(modules_input)
        except ValueError:
            print("❌ Invalid module count. Using 1.")
            modules = 1

        # Perform search
        print(f"\n🔍 Searching for: {ram_type} {size} ({modules} modules)...")
        print("This may take a minute...\n")

        result = self.search_prices(ram_type, size, modules)

        if result['success']:
            print("\n✅ Search completed!")
            print(result['result'])
        else:
            print(f"\n❌ Search failed: {result.get('error', 'Unknown error')}")

        print("\n" + "=" * 60)
