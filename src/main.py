#!/usr/bin/env python3
"""
RAM Price Scraper Agent - CLI Interface
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agent.ram_agent import RAMPriceAgent
from src.utils.logger import logger


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="AI-powered RAM price comparison agent for Greek e-commerce sites",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python -m src.main

  # Direct search
  python -m src.main --ram-type DDR5 --size 32GB --modules 2

  # Single module search
  python -m src.main --ram-type DDR4 --size 16GB --modules 1

Supported Sites:
  - Skroutz.gr
  - Plaisio.gr
  - e-shop.gr
  - Public.gr
        """
    )

    parser.add_argument(
        '--ram-type',
        type=str,
        choices=['DDR4', 'DDR5', 'ddr4', 'ddr5'],
        help='RAM type (DDR4 or DDR5)'
    )

    parser.add_argument(
        '--size',
        type=str,
        choices=['16GB', '32GB', '16gb', '32gb'],
        help='RAM size (16GB or 32GB)'
    )

    parser.add_argument(
        '--modules',
        type=int,
        choices=[1, 2],
        help='Number of modules (1 for single stick, 2 for kit)'
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run in interactive mode (default if no arguments provided)'
    )

    return parser.parse_args()


def main():
    """Main CLI entry point."""
    args = parse_arguments()

    # Print banner
    print("\n" + "=" * 70)
    print("🚀 RAM Price Scraper Agent")
    print("   AI-powered price comparison for Greek e-commerce sites")
    print("=" * 70)

    try:
        # Initialize agent
        agent = RAMPriceAgent()

        # Determine mode
        if args.ram_type and args.size and args.modules:
            # Direct search mode
            ram_type = args.ram_type.upper()
            size = args.size.upper()
            modules = args.modules

            print(f"\n🔍 Searching for: {ram_type} {size} ({modules} {'module' if modules == 1 else 'modules/kit'})")
            print("📡 Scraping sites: Skroutz, Plaisio, e-shop, Public")
            print("\n⏳ Please wait, this may take a minute...\n")

            result = agent.search_prices(ram_type, size, modules)

            if result['success']:
                print("\n✅ Search completed successfully!\n")
                print(result['result'])
            else:
                print(f"\n❌ Search failed: {result.get('error', 'Unknown error')}")
                sys.exit(1)

        else:
            # Interactive mode
            if not args.interactive and (args.ram_type or args.size or args.modules):
                print("\n⚠️  Warning: All three parameters (--ram-type, --size, --modules) required for direct search.")
                print("   Switching to interactive mode...\n")

            agent.interactive_search()

    except KeyboardInterrupt:
        print("\n\n⏹️  Search cancelled by user.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\n❌ Error: {e}")
        print("\nPlease check:")
        print("  1. Your .env file contains a valid GEMINI_API_KEY")
        print("  2. You have an active internet connection")
        print("  3. Chrome/Chromium is installed")
        sys.exit(1)

    print("\n" + "=" * 70)
    print("✨ Thank you for using RAM Price Scraper Agent!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
