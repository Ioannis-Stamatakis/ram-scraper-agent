# RAM Price Scraper Agent

AI-powered RAM price comparison agent that scrapes prices from major Greek e-commerce websites using smolagents and Google Gemini Flash API.

## Features

- Scrapes RAM prices from 4 major Greek e-commerce sites:
  - Skroutz.gr
  - Plaisio.gr
  - e-shop.gr
  - Public.gr
- Supports DDR4 and DDR5 RAM
- Searches for 16GB or 32GB configurations
- Handles single modules or kits (2 modules)
- AI-powered price comparison and ranking
- Selenium-based scraping for JavaScript-rendered content

## Prerequisites

- Python 3.10 or higher
- Google Chrome or Chromium browser
- Google Gemini API key ([Get one here](https://aistudio.google.com/app/apikey))

## Installation

1. Clone or download this repository

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file from template:
```bash
cp .env.example .env
```

5. Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY=your_actual_api_key_here
```

## Usage

### Interactive Mode
```bash
python -m src.main
```

The agent will prompt you for:
- RAM Type (DDR4 or DDR5)
- RAM Size (16GB or 32GB)
- Module Count (1 for single stick, 2 for kit)

### Command-Line Arguments
```bash
python -m src.main --ram-type DDR5 --size 32GB --modules 2
```

### Example Output
```
🔍 Searching for: DDR5 32GB (2 modules/kit) across 4 Greek stores...

✓ Skroutz.gr: Found 12 products
✓ Plaisio.gr: Found 8 products
✓ e-shop.gr: Found 5 products
✓ Public.gr: Found 3 products

📊 Top 5 Best Deals:

1. Corsair Vengeance DDR5 32GB (2x16GB) 5600MHz
   💰 €124.90 (€3.90/GB)
   🏪 e-shop.gr
   🔗 https://www.e-shop.gr/...
   ✅ In Stock
```

## Project Structure

```
RamScraperAgent/
├── config/               # Configuration files
│   ├── settings.py      # Environment and config loader
│   └── sites.yaml       # Site-specific selectors
├── src/
│   ├── agent/           # AI agent orchestration
│   ├── tools/           # smolagents custom tools
│   ├── scrapers/        # Site-specific scrapers
│   ├── models/          # Data models
│   └── utils/           # Utilities (logging, rate limiting)
└── main.py              # CLI entry point
```

## Troubleshooting

### ChromeDriver Issues
The script automatically downloads ChromeDriver. If you encounter issues:
```bash
pip install --upgrade webdriver-manager
```

### API Key Errors
Verify your `.env` file contains a valid Gemini API key:
```bash
cat .env | grep GEMINI_API_KEY
```

### Site Structure Changes
If a site returns no results, selectors may need updating in `config/sites.yaml`.

### Rate Limiting
If you're getting blocked, increase delays in `.env`:
```
RATE_LIMIT_CALLS=3
RATE_LIMIT_PERIOD=60
```

## Supported Specifications

| RAM Type | Sizes | Module Counts |
|----------|-------|---------------|
| DDR4     | 16GB, 32GB | 1, 2 |
| DDR5     | 16GB, 32GB | 1, 2 |

## Technical Details

- **Framework**: smolagents with LiteLLM
- **AI Model**: Google Gemini Flash 2.0
- **Scraping**: Selenium with headless Chrome
- **Language**: Greek (el-GR)
- **Rate Limiting**: 5 requests/minute per site
- **Parallel Scraping**: All sites scraped concurrently

## License

MIT License - Feel free to use and modify as needed.
