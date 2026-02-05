"""
Demo: Portfolio Consolidation System
Quick examples showing how to use the parser and downloader
"""

from portfolio_parser import PortfolioParser
import pandas as pd


def demo_basic_parsing():
    """Demo 1: Basic parsing of existing file"""
    print("="*60)
    print("DEMO 1: Basic Parsing")
    print("="*60)
    
    # Parse portfolio file
    parser = PortfolioParser('/mnt/user-data/uploads/Monthly_Portfolio-31_12_25.xlsx')
    df = parser.parse_all_schemes()
    
    # Display summary
    print(f"\n📊 Summary Statistics:")
    print(f"   Total holdings: {len(df):,}")
    print(f"   Unique schemes: {df['scheme_name'].nunique()}")
    print(f"   AMC: {parser.amc_name}")
    print(f"   Reporting Date: {parser.reporting_date}")
    
    print(f"\n📈 Holdings by Instrument Type:")
    type_counts = df.groupby('instrument_type').size()
    for inst_type, count in type_counts.items():
        print(f"   {inst_type}: {count:,}")
    
    print(f"\n💰 Top 5 Schemes by Number of Holdings:")
    top_schemes = df.groupby('scheme_name').size().sort_values(ascending=False).head(5)
    for scheme, count in top_schemes.items():
        print(f"   {scheme[:50]}: {count}")
    
    # Export
    output_file = 'demo_output.csv'
    df.to_csv(output_file, index=False)
    print(f"\n✅ Exported to: {output_file}")
    
    return df


def demo_data_analysis():
    """Demo 2: Analyze the consolidated data"""
    print("\n" + "="*60)
    print("DEMO 2: Data Analysis Examples")
    print("="*60)
    
    df = pd.read_csv('consolidated_portfolio.csv')
    
    # Top equity holdings across all schemes
    print("\n🔝 Top 10 Equity Holdings (by market value):")
    equity_df = df[df['instrument_type'] == 'Equity'].copy()
    top_equity = equity_df.nlargest(10, 'market_value_lakhs')
    
    for idx, row in top_equity.iterrows():
        print(f"   {row['instrument_name'][:40]:40} | "
              f"₹{row['market_value_lakhs']:>10,.2f} L | "
              f"{row['pct_nav']*100:>5.2f}%")
    
    # Debt instrument ratings distribution
    print("\n📊 Debt Instruments by Rating:")
    debt_df = df[df['instrument_type'] == 'Debt'].copy()
    rating_dist = debt_df.groupby('industry_rating').size().sort_values(ascending=False)
    
    for rating, count in rating_dist.head(5).items():
        print(f"   {rating}: {count} instruments")
    
    # Scheme concentration analysis
    print("\n🎯 Scheme Concentration (Top holdings > 5% NAV):")
    concentrated = df[df['pct_nav'] > 0.05].copy()
    schemes_with_concentration = concentrated.groupby('scheme_name').size()
    
    print(f"   {len(schemes_with_concentration)} schemes have holdings > 5% NAV")
    print(f"   Highest: {concentrated['pct_nav'].max()*100:.2f}%")
    

def demo_filtering():
    """Demo 3: Filter and export specific data"""
    print("\n" + "="*60)
    print("DEMO 3: Filtering Examples")
    print("="*60)
    
    df = pd.read_csv('consolidated_portfolio.csv')
    
    # Filter 1: Equity holdings in Banks sector
    print("\n🏦 Bank Sector Equity Holdings:")
    banks = df[(df['instrument_type'] == 'Equity') & 
               (df['industry_rating'] == 'Banks')].copy()
    print(f"   Found {len(banks)} bank holdings")
    print(f"   Unique instruments: {banks['instrument_name'].nunique()}")
    print(f"   Total value: ₹{banks['market_value_lakhs'].sum():,.2f} Lakhs")
    
    # Filter 2: High-grade debt (AAA rated)
    print("\n⭐ AAA-Rated Debt Instruments:")
    aaa_debt = df[(df['instrument_type'] == 'Debt') & 
                  (df['industry_rating'].str.contains('AAA', na=False))].copy()
    print(f"   Found {len(aaa_debt)} AAA-rated debt holdings")
    print(f"   Total value: ₹{aaa_debt['market_value_lakhs'].sum():,.2f} Lakhs")
    
    # Export filtered data
    banks.to_csv('demo_bank_holdings.csv', index=False)
    aaa_debt.to_csv('demo_aaa_debt.csv', index=False)
    print("\n✅ Exported filtered datasets")


def demo_automation_info():
    """Demo 4: Show automation capabilities"""
    print("\n" + "="*60)
    print("DEMO 4: Automation Capabilities")
    print("="*60)
    
    print("\n🤖 Automated Download + Parse:")
    print("""
    # Download latest Axis portfolio and parse
    python portfolio_downloader.py --amc axis
    
    # Download specific month
    python portfolio_downloader.py --amc axis --month "December 2025"
    
    # Programmatic usage:
    from portfolio_downloader import download_and_parse
    df = download_and_parse(amc_code='axis', output_csv='latest.csv')
    """)
    
    print("\n📅 Recommended Automation Schedule:")
    print("""
    1. Run on 5th of each month (after AMCs publish data)
    2. Set up cron job:
       0 9 5 * * cd /path/to/project && python portfolio_downloader.py --amc axis
    
    3. Add error notifications:
       - Email on download failure
       - Slack notification on successful consolidation
    """)


if __name__ == "__main__":
    print("\n🚀 Portfolio Consolidation System - Demo")
    print("   Processing Axis MF Portfolio (Dec 31, 2025)\n")
    
    # Run all demos
    df = demo_basic_parsing()
    demo_data_analysis()
    demo_filtering()
    demo_automation_info()
    
    print("\n" + "="*60)
    print("✨ Demo Complete!")
    print("="*60)
    print("\nGenerated files:")
    print("  - demo_output.csv (full consolidated data)")
    print("  - demo_bank_holdings.csv (filtered: bank equities)")
    print("  - demo_aaa_debt.csv (filtered: AAA debt)")
    print("\nFor more info, see README.md")
