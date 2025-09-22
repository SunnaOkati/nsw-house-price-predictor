# NSW House Price Data Extractor

A hobby project to extract and analyze NSW property sales data from official PSI (Property Sales Information) files.

## What it does
- Parses weekly ZIP files from NSW property sales data
- Extracts property details, legal descriptions, and transaction participants
- Normalizes addresses, dates, and prices into a clean dataset
- Merges related records for comprehensive property sale information

## Quick start
```bash
# Install dependencies
uv sync

# Run the data extraction notebook
jupyter notebook property_price_extractor.ipynb
```

Built with Python 🐍 and pandas 📊
