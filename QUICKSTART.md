# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Parse Your Portfolio File
```bash
# Basic usage - single consolidated CSV
python portfolio_parser.py your_portfolio.xlsx

# OR create separate files by type (Equity/Debt/Cash)
python portfolio_parser.py your_portfolio.xlsx --separate
```

### Step 3: Analyze the Data
```python
import pandas as pd

# Load consolidated data
df = pd.read_csv('consolidated_portfolio.csv')

# Quick stats
print(f"Total holdings: {len(df):,}")
print(df.groupby('instrument_type').size())

# Top holdings
top_10 = df.nlargest(10, 'market_value_lakhs')
print(top_10[['instrument_name', 'market_value_lakhs', 'pct_nav']])
```

## 📊 What You Get

### Output Files

1. **consolidated_portfolio.csv** - All holdings in one file
   - 5,282 rows (from sample file)
   - 10 columns with comprehensive data
   - Ready for Excel, Tableau, Power BI, Python analysis

2. **Optional: Separate by type**
   - consolidated_portfolio_equity.csv (3,658 holdings)
   - consolidated_portfolio_debt.csv (1,523 holdings)
   - consolidated_portfolio_cash_equivalent.csv (101 holdings)

### Data Schema

```
amc_name             → AMC name (e.g., "Axis")
scheme_name          → Fund name
instrument_name      → Security name
instrument_type      → Equity/Debt/Cash Equivalent
isin                 → ISIN code (if available)
industry_rating      → Sector (equity) or Rating (debt)
quantity             → Number of units
market_value_lakhs   → Value in lakhs (₹)
pct_nav              → % of NAV (0-1 scale)
reporting_date       → Portfolio date (YYYY-MM-DD)
```

## 🤖 Automation (Optional)

For automatic monthly downloads from AMC websites:

```bash
# Install Selenium + ChromeDriver (one-time setup)
# Ubuntu: sudo apt-get install chromium-browser chromium-chromedriver
# macOS: brew install chromedriver

# Download latest + parse automatically
python portfolio_downloader.py --amc axis

# Schedule monthly (add to crontab)
0 9 5 * * cd /path/to/project && python portfolio_downloader.py --amc axis
```

## 💡 Common Use Cases

### 1. Portfolio Summary
```python
df = pd.read_csv('consolidated_portfolio.csv')
print(df.groupby(['scheme_name', 'instrument_type']).agg({
    'market_value_lakhs': 'sum',
    'instrument_name': 'count'
}))
```

### 2. Sector Exposure (Equity)
```python
equity = df[df['instrument_type'] == 'Equity']
sector_exposure = equity.groupby('industry_rating')['market_value_lakhs'].sum()
print(sector_exposure.sort_values(ascending=False))
```

### 3. Credit Quality (Debt)
```python
debt = df[df['instrument_type'] == 'Debt']
credit_dist = debt.groupby('industry_rating').size()
print(credit_dist)
```

### 4. Top Holdings Across All Schemes
```python
top_holdings = df.groupby('instrument_name').agg({
    'market_value_lakhs': 'sum',
    'scheme_name': 'count'
}).sort_values('market_value_lakhs', ascending=False).head(20)
```

## 📚 Next Steps

- See **README.md** for complete documentation
- Run **demo.py** for interactive examples
- Check **portfolio_downloader.py** for automation details

## ❓ Troubleshooting

**Problem**: Empty CSV output
- Check if Excel file has expected structure
- Verify scheme sheets exist (not just Index)
- Look for "Name of the Instrument" header

**Problem**: Missing some holdings
- Ensure holdings have market_value (not "NIL")
- Check for proper section headers (Equity, Debt, etc.)

**Problem**: Wrong AMC name
- Parser auto-detects from scheme names
- To override: modify `_detect_amc()` method

## ✅ Sample Results

From Axis MF December 2025 file:
- ✓ Parsed 87 schemes successfully
- ✓ Extracted 5,282 total holdings
- ✓ Processed 3,658 equity + 1,523 debt + 101 cash holdings
- ✓ Generated consolidated CSV in <5 seconds

---

**Need Help?** Check README.md or run: `python demo.py`
