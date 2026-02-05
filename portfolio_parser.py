"""
Portfolio Parser - Extract and consolidate mutual fund portfolio holdings
"""
import pandas as pd
import openpyxl
from pathlib import Path
from datetime import datetime
import re


class PortfolioParser:
    def __init__(self, excel_file):
        self.excel_file = excel_file
        self.wb = openpyxl.load_workbook(excel_file, data_only=True)
        self.amc_name = self._detect_amc()
        self.reporting_date = self._extract_reporting_date()
        
    def _detect_amc(self):
        """Detect AMC name from Index sheet or first scheme sheet"""
        try:
            index_sheet = self.wb['Index']
            # Try to find AMC name in first scheme name
            for row in index_sheet.iter_rows(min_row=2, max_row=10, values_only=True):
                if row[2]:  # Scheme name column
                    scheme_name = str(row[2])
                    # Extract AMC name (first word before space)
                    amc = scheme_name.split()[0]
                    return amc
        except:
            pass
        return "Unknown AMC"
    
    def _extract_reporting_date(self):
        """Extract reporting date from first scheme sheet"""
        try:
            first_scheme = [s for s in self.wb.sheetnames if s != 'Index'][0]
            sheet = self.wb[first_scheme]
            
            # Look for date in first few rows
            for row in sheet.iter_rows(min_row=1, max_row=5, values_only=True):
                for cell in row:
                    if cell and isinstance(cell, str):
                        # Match patterns like "December 31, 2025" or "31/12/2025"
                        date_match = re.search(r'(\w+ \d{1,2}, \d{4})|(\d{1,2}/\d{1,2}/\d{4})', cell)
                        if date_match:
                            date_str = date_match.group()
                            try:
                                return pd.to_datetime(date_str).strftime('%Y-%m-%d')
                            except:
                                pass
        except:
            pass
        return datetime.now().strftime('%Y-%m-%d')
    
    def _parse_scheme_sheet(self, sheet_name):
        """Parse individual scheme sheet and extract holdings"""
        sheet = self.wb[sheet_name]
        holdings = []
        
        # Find scheme name (usually in first row)
        scheme_name = None
        for row in sheet.iter_rows(min_row=1, max_row=2, values_only=True):
            if row[1]:
                scheme_name = str(row[1])
                break
        
        # Find header row (contains "Name of the Instrument")
        header_row = None
        for idx, row in enumerate(sheet.iter_rows(min_row=1, max_row=10, values_only=True), 1):
            if any(cell and 'Name of the Instrument' in str(cell) for cell in row):
                header_row = idx
                break
        
        if not header_row:
            return holdings
        
        # Parse holdings
        current_instrument_type = None
        in_holdings_section = False
        
        for row in sheet.iter_rows(min_row=header_row + 1, values_only=True):
            # Detect instrument type sections
            if row[1]:
                text = str(row[1]).strip()
                
                # Section headers
                if 'Equity' in text and 'Equity related' in text:
                    current_instrument_type = 'Equity'
                    in_holdings_section = False
                    continue
                elif 'Debt Instruments' in text:
                    current_instrument_type = 'Debt'
                    in_holdings_section = False
                    continue
                elif 'Reverse Repo' in text or 'TREPS' in text:
                    current_instrument_type = 'Cash Equivalent'
                    in_holdings_section = False
                    continue
                
                # Sub-sections
                if 'Listed' in text or 'awaiting listing' in text:
                    in_holdings_section = True
                    continue
                elif 'Privately placed' in text or 'Unlisted' in text:
                    in_holdings_section = True
                    continue
                
                # Skip total rows
                if any(keyword in text.lower() for keyword in ['total', 'sub total', 'grand total', 'net receivables']):
                    continue
                
                # Skip footnotes
                if text.startswith('~') or text.startswith('^') or text.startswith('*'):
                    break
                
                # Parse actual holding
                if in_holdings_section or current_instrument_type == 'Cash Equivalent':
                    instrument_name = text
                    isin = row[2] if len(row) > 2 else None
                    industry_rating = row[3] if len(row) > 3 else None
                    quantity = row[4] if len(row) > 4 else None
                    market_value = row[5] if len(row) > 5 else None
                    pct_nav = row[6] if len(row) > 6 else None
                    
                    # Validate this is a real holding
                    if market_value and market_value != 'NIL':
                        try:
                            market_value_float = float(market_value)
                            pct_nav_float = float(pct_nav) if pct_nav else None
                            
                            holdings.append({
                                'amc_name': self.amc_name,
                                'scheme_name': scheme_name,
                                'instrument_name': instrument_name,
                                'instrument_type': current_instrument_type,
                                'isin': isin if isin else None,
                                'industry_rating': industry_rating,
                                'quantity': quantity,
                                'market_value_lakhs': market_value_float,
                                'pct_nav': pct_nav_float,
                                'reporting_date': self.reporting_date
                            })
                        except (ValueError, TypeError):
                            pass
        
        return holdings
    
    def parse_all_schemes(self):
        """Parse all scheme sheets and consolidate"""
        all_holdings = []
        
        scheme_sheets = [s for s in self.wb.sheetnames if s != 'Index']
        
        for sheet_name in scheme_sheets:
            try:
                holdings = self._parse_scheme_sheet(sheet_name)
                all_holdings.extend(holdings)
            except Exception as e:
                print(f"Warning: Error parsing {sheet_name}: {e}")
        
        return pd.DataFrame(all_holdings)
    
    def export_to_csv(self, output_path='consolidated_portfolio.csv', separate_by_type=False):
        """Export consolidated holdings to CSV"""
        df = self.parse_all_schemes()
        
        if separate_by_type:
            # Create separate files for each instrument type
            base_path = Path(output_path)
            for inst_type in df['instrument_type'].unique():
                if pd.notna(inst_type):
                    type_df = df[df['instrument_type'] == inst_type]
                    type_file = base_path.parent / f"{base_path.stem}_{inst_type.lower().replace(' ', '_')}.csv"
                    type_df.to_csv(type_file, index=False)
                    print(f"Exported {len(type_df)} {inst_type} holdings to {type_file}")
        else:
            df.to_csv(output_path, index=False)
            print(f"Exported {len(df)} total holdings to {output_path}")
        
        return df


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portfolio_parser.py <excel_file> [--separate]")
        sys.exit(1)
    
    excel_file = sys.argv[1]
    separate = '--separate' in sys.argv
    
    parser = PortfolioParser(excel_file)
    df = parser.export_to_csv(separate_by_type=separate)
    
    print(f"\nSummary:")
    print(f"Total holdings: {len(df)}")
    print(f"Unique schemes: {df['scheme_name'].nunique()}")
    print(f"\nHoldings by type:")
    print(df.groupby('instrument_type').size())
