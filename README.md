# Mutual Fund Portfolio Consolidation System

A Python-based solution for automatically downloading, parsing, and consolidating mutual fund portfolio holdings from AMC (Asset Management Company) websites into structured CSV files.

## 📋 Overview

This system provides two main components:
1. **Portfolio Parser** - Extracts and consolidates portfolio data from Excel files
2. **Portfolio Downloader** - Automates downloading monthly portfolio statements from AMC websites

## 🗂️ Data Model

### Schema Design

The consolidated output uses a **generic, AMC-agnostic schema** suitable for any Asset Management Company:

| Field | Type | Description |
|-------|------|-------------|
| `amc_name` | String | Name of the Asset Management Company (e.g., "Axis", "HDFC") |
| `scheme_name` | String | Full name of the mutual fund scheme |
| `instrument_name` | String | Name of the security/instrument held |
| `instrument_type` | String | Category: "Equity", "Debt", or "Cash Equivalent" |
| `isin` | String | International Securities Identification Number (nullable) |
| `industry_rating` | String | For Equity: Industry sector; For Debt: Credit rating |
| `quantity` | Float | Number of units/shares held (nullable for some instruments) |
| `market_value_lakhs` | Float | Market value in lakhs (1 lakh = 100,000 INR) |
| `pct_nav` | Float | Percentage of Net Asset Value (0-1 scale, e.g., 0.05 = 5%) |
| `reporting_date` | Date | Portfolio reporting date (YYYY-MM-DD format) |

### Output Formats

**Option 1: Single consolidated file**
- `consolidated_portfolio.csv` - All holdings across all schemes and instrument types

**Option 2: Separate files by instrument type**
- `consolidated_portfolio_equity.csv` - Equity holdings only
- `consolidated_portfolio_debt.csv` - Debt instruments only  
- `consolidated_portfolio_cash_equivalent.csv` - Cash and cash equivalents

### Key Assumptions

1. **Excel Structure**: Each scheme has its own worksheet with:
   - Scheme name in first row
   - "Monthly Portfolio Statement" header with date
   - Column headers: "Name of the Instrument", "ISIN", "Industry / Rating", etc.
   - Holdings grouped by instrument type (Equity, Debt, etc.)

2. **Data Extraction Rules**:
   - Only actual holdings are extracted (skips subtotals, grand totals, footnotes)
   - Instrument type is inferred from section headers
   - Rows with "NIL" or missing market values are excluded
   - Cash equivalents include TREPS, reverse repos, and similar instruments

3. **Generic Design**: 
   - Schema works for any AMC (not specific to Axis)
   - Can handle varying column orders
   - Flexible parsing logic adapts to different formats

## 🚀 Installation

### Prerequisites

```bash
# Python 3.8 or higher
python --version

# Required packages
pip install pandas openpyxl selenium
```

### For Web Automation (Optional)

To use the automated downloader, you need Chrome/Chromium and ChromeDriver:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install chromium-browser chromium-chromedriver
```

**macOS:**
```bash
brew install --cask google-chrome
brew install chromedriver
```

**Windows:**
- Download Chrome from https://www.google.com/chrome/
- Download ChromeDriver from https://chromedriver.chromium.org/

## 📖 Usage

### Basic Usage: Parse Existing File

```bash
# Parse and consolidate into single CSV
python portfolio_parser.py Monthly_Portfolio-31_12_25.xlsx

# Parse and create separate CSVs by instrument type
python portfolio_parser.py Monthly_Portfolio-31_12_25.xlsx --separate
```

### Advanced Usage: Automated Download + Parse

```bash
# Download latest Axis MF portfolio and parse
python portfolio_downloader.py --amc axis --output my_portfolio.csv

# Download specific month
python portfolio_downloader.py --amc axis --month "December 2025"

# List supported AMCs
python portfolio_downloader.py --list

# Download only (no parsing)
python portfolio_downloader.py --amc axis --download-only
```

### Programmatic Usage

```python
from portfolio_parser import PortfolioParser

# Parse Excel file
parser = PortfolioParser('Monthly_Portfolio-31_12_25.xlsx')
df = parser.parse_all_schemes()

# Export to CSV
df.to_csv('output.csv', index=False)

# Get summary statistics
print(f"Total holdings: {len(df)}")
print(f"Unique schemes: {df['scheme_name'].nunique()}")
print(df.groupby('instrument_type').size())
```

```python
from portfolio_downloader import download_and_parse

# Complete workflow: download + parse + export
df = download_and_parse(
    amc_code='axis',
    target_month='December 2025',
    output_csv='portfolio.csv'
)
```

## 🔧 Automation Approach

### Architecture

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│  AMC Website    │ ───> │   Downloader     │ ───> │  Excel File     │
│  (Portfolio     │      │   (Selenium)     │      │  (.xlsx)        │
│   Section)      │      └──────────────────┘      └─────────────────┘
└─────────────────┘                                          │
                                                             │
                                                             ▼
                                                    ┌─────────────────┐
                                                    │   Parser        │
                                                    │   (openpyxl +   │
                                                    │    pandas)      │
                                                    └─────────────────┘
                                                             │
                                                             ▼
                                                    ┌─────────────────┐
                                                    │  CSV Output     │
                                                    │  (Consolidated) │
                                                    └─────────────────┘
```

### Step-by-Step Process

**1. Website Navigation (Selenium)**
- Launch headless Chrome browser
- Navigate to AMC's portfolio download page
- Identify download section using XPath/CSS selectors

**2. File Download**
- Locate latest monthly portfolio link
- Filter by target month if specified
- Click download and wait for completion
- Retrieve downloaded file from downloads directory

**3. Parsing (openpyxl + pandas)**
- Open Excel workbook
- Iterate through all scheme worksheets
- Extract holdings using pattern matching
- Clean and normalize data

**4. Consolidation**
- Merge holdings from all schemes
- Add metadata (AMC name, reporting date)
- Export to CSV in standard format

### Extensibility

To add support for a new AMC:

```python
# In portfolio_downloader.py, add to AMC_CONFIGS:

'new_amc': {
    'name': 'New AMC Name',
    'url': 'https://www.newamc.com/downloads',
    'selectors': {
        'download_section': '//div[@id="portfolio-section"]',
        'latest_file': '//a[contains(@href, "portfolio.xlsx")]'
    }
}
```

### Current Limitations

1. **Website Structure Changes**: If AMC redesigns their website, selectors may need updating
2. **CAPTCHA/Authentication**: Not currently supported; assumes public downloads
3. **Rate Limiting**: No built-in delay/throttling for multiple downloads
4. **Error Recovery**: Basic error handling; may need manual intervention for complex cases

### Recommendations for Production

- **Cron/Scheduled Jobs**: Run monthly after AMCs publish portfolios
- **Monitoring**: Log successful/failed downloads
- **Version Control**: Track selector changes for different AMC websites
- **Notification**: Email alerts on download/parse failures
- **Data Validation**: Check for anomalies (missing ISINs, extreme % NAV values)

## 📊 Sample Output

From the provided Axis MF file (December 31, 2025):

```
Total holdings: 5,282
Unique schemes: 87

Holdings by type:
- Equity: 3,658
- Debt: 1,523  
- Cash Equivalent: 101
```

**Sample rows from consolidated_portfolio.csv:**

```csv
amc_name,scheme_name,instrument_name,instrument_type,isin,industry_rating,quantity,market_value_lakhs,pct_nav,reporting_date
Axis,Axis Large Cap Fund,HDFC Bank Limited,Equity,INE040A01034,Banks,32437076.0,321516.2973,0.0958,2025-12-31
Axis,Axis Large Cap Fund,ICICI Bank Limited,Equity,INE090A01021,Banks,19897888.0,267208.738,0.0796,2025-12-31
Axis,Axis Banking & PSU Debt Fund,7.40% Government of India,Debt,IN000326C040,Sovereign,4726000.0,4672.2276,0.5706,2025-12-31
```

## 🛠️ Troubleshooting

**"ChromeDriver not found"**
- Ensure ChromeDriver is installed and in PATH
- Or specify path in Selenium options

**"No portfolio files found"**
- Website structure may have changed
- Update selectors in `AMC_CONFIGS`
- Check if download requires login

**"Empty CSV generated"**
- Verify Excel file structure matches expected format
- Check if scheme sheets are properly named
- Review parser logs for errors

**"Formula errors in output"**
- This parser extracts values, not formulas
- Output is static data suitable for analysis

## 📝 Development Notes

### Code Structure

```
portfolio_parser.py       # Core parsing logic
portfolio_downloader.py   # Web automation
consolidated_portfolio.csv           # Single file output
consolidated_portfolio_equity.csv    # By instrument type
consolidated_portfolio_debt.csv
consolidated_portfolio_cash_equivalent.csv
README.md                 # This file
```

### Testing

```python
# Test parser with sample file
parser = PortfolioParser('test_portfolio.xlsx')
df = parser.parse_all_schemes()
assert len(df) > 0
assert 'amc_name' in df.columns
assert df['pct_nav'].max() <= 1.0
```

### Performance

- Parsing 87 schemes with 5,282 holdings: ~5 seconds
- Web download time: 10-30 seconds (depends on file size and network)
- Memory usage: <200MB for typical portfolio files

## 📄 License

This project is provided as-is for educational and personal use.

## 🤝 Contributing

To add support for additional AMCs:
1. Identify the portfolio download page URL
2. Determine the selectors for download links  
3. Add configuration to `AMC_CONFIGS`
4. Test with recent portfolio files
5. Submit updates with sample output

## ✅ Deliverables Checklist

- [x] **Code**: Parser and downloader scripts
- [x] **CSV Files**: Consolidated portfolio data in generic schema
- [x] **README**: Complete documentation with:
  - [x] Data model and schema
  - [x] Assumptions and design decisions
  - [x] Automation approach and architecture
  - [x] Installation instructions
  - [x] Usage examples
  - [x] Troubleshooting guide
  - [x] Extensibility guidance
