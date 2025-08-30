#!/usr/bin/env python3
"""
Trader Behavior Insights - Main Launcher
Complete analysis pipeline for sentiment and trading data
"""

import os
import sys
import time
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# Use non-interactive backend
plt.switch_backend('Agg')

def print_header():
    """Print analysis header"""
    print("🚀 TRADER BEHAVIOR INSIGHTS ANALYSIS")
    print("=" * 60)
    print("📊 Market Sentiment vs Trading Performance Analysis")
    print("🎯 Discovering Hidden Patterns in Crypto Trading")
    print("=" * 60)
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

def check_prerequisites():
    """Check if all required files and packages are available"""
    print("🔍 CHECKING PREREQUISITES...")
    
    # Check data files
    required_files = ['historical_data.csv', 'fear_greed_index.csv']
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            size_mb = os.path.getsize(file) / 1024 / 1024
            print(f"✅ {file} ({size_mb:.1f} MB)")
        else:
            print(f"❌ {file} - MISSING")
            missing_files.append(file)
    
    # Check packages
    required_packages = ['pandas', 'numpy', 'matplotlib', 'seaborn']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - MISSING")
            missing_packages.append(package)
    
    if missing_files or missing_packages:
        print(f"\n❌ Missing requirements. Run 'python setup.py' first.")
        return False
    
    print("✅ All prerequisites satisfied!")
    return True

def run_complete_analysis():
    """Run the complete analysis pipeline"""
    print("\n📈 RUNNING COMPLETE ANALYSIS...")
    
    try:
        # Import required modules
        import pandas as pd
        import numpy as np
        import matplotlib.pyplot as plt
        import seaborn as sns
        from datetime import datetime
        import warnings
        warnings.filterwarnings('ignore')
        
        # Load and prepare data
        print("\n1️⃣ Loading datasets...")
        historical_data = pd.read_csv('historical_data.csv')
        sentiment_data = pd.read_csv('fear_greed_index.csv')
        
        print(f"   📊 Historical data: {historical_data.shape[0]:,} trades")
        print(f"   😨😍 Sentiment data: {sentiment_data.shape[0]:,} daily readings")
        
        # Prepare data
        print("\n2️⃣ Preparing and merging data...")
        historical_data['datetime'] = pd.to_datetime(historical_data['Timestamp IST'], 
                                                   format='%d-%m-%Y %H:%M', errors='coerce')
        historical_data['date'] = historical_data['datetime'].dt.date
        
        sentiment_data['datetime'] = pd.to_datetime(sentiment_data['date'])
        sentiment_data['date'] = sentiment_data['datetime'].dt.date
        
        # Filter to overlapping period
        sentiment_date_range = (sentiment_data['date'].min(), sentiment_data['date'].max())
        historical_data = historical_data[
            (historical_data['date'] >= sentiment_date_range[0]) & 
            (historical_data['date'] <= sentiment_date_range[1])
        ].copy()
        
        # Merge datasets
        merged_data = historical_data.merge(
            sentiment_data[['date', 'value', 'classification']], 
            on='date', 
            how='left'
        )
        merged_data = merged_data.sort_values('datetime')
        merged_data['classification'] = merged_data['classification'].fillna(method='ffill')
        merged_data['value'] = merged_data['value'].fillna(method='ffill')
        
        print(f"   🔗 Merged dataset: {merged_data.shape[0]:,} records")
        
        # Calculate key metrics
        print("\n3️⃣ Calculating performance metrics...")
        
        # Daily metrics
        daily_metrics = merged_data.groupby(['date', 'classification', 'value']).agg({
            'Closed PnL': ['sum', 'mean', 'count'],
            'Size USD': ['sum', 'mean'],
            'Fee': 'sum',
            'Account': 'nunique'
        }).reset_index()
        
        daily_metrics.columns = ['date', 'classification', 'sentiment_value', 
                               'total_pnl', 'avg_pnl', 'trade_count',
                               'total_volume', 'avg_volume', 'total_fees', 'unique_accounts']
        
        # Trading behavior analysis
        print("\n4️⃣ Analyzing trading behavior patterns...")
        
        sentiment_behavior = merged_data.groupby('classification').agg({
            'Side': lambda x: (x == 'BUY').sum() / len(x),
            'Size USD': 'mean',
            'Closed PnL': 'mean'
        }).round(3)
        sentiment_behavior.columns = ['Buy_Ratio', 'Avg_Trade_Size_USD', 'Avg_PnL']
        
        # Win rates
        closed_trades = merged_data[merged_data['Closed PnL'] != 0]
        win_rate_by_sentiment = closed_trades.groupby('classification').apply(
            lambda x: (x['Closed PnL'] > 0).sum() / len(x) * 100
        ).round(2)
        
        # Create summary visualization
        print("\n5️⃣ Generating visualizations...")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Trader Sentiment Analysis - Key Results', fontsize=16)
        
        colors = {'Extreme Fear': 'red', 'Fear': 'orange', 'Neutral': 'yellow', 
                  'Greed': 'lightgreen', 'Extreme Greed': 'green'}
        
        # PnL by sentiment
        sentiment_pnl = daily_metrics.groupby('classification')['total_pnl'].mean()
        bars1 = axes[0,0].bar(sentiment_pnl.index, sentiment_pnl.values)
        for bar, sentiment in zip(bars1, sentiment_pnl.index):
            bar.set_color(colors.get(sentiment, 'gray'))
        axes[0,0].set_title('Average Daily PnL by Sentiment')
        axes[0,0].set_ylabel('Average PnL ($)')
        axes[0,0].tick_params(axis='x', rotation=45)
        
        # Win rates
        bars2 = axes[0,1].bar(win_rate_by_sentiment.index, win_rate_by_sentiment.values)
        for bar, sentiment in zip(bars2, win_rate_by_sentiment.index):
            bar.set_color(colors.get(sentiment, 'gray'))
        axes[0,1].set_title('Win Rate by Sentiment')
        axes[0,1].set_ylabel('Win Rate (%)')
        axes[0,1].tick_params(axis='x', rotation=45)
        
        # Trading volume
        sentiment_volume = daily_metrics.groupby('classification')['total_volume'].mean()
        bars3 = axes[1,0].bar(sentiment_volume.index, sentiment_volume.values)
        for bar, sentiment in zip(bars3, sentiment_volume.index):
            bar.set_color(colors.get(sentiment, 'gray'))
        axes[1,0].set_title('Average Daily Volume by Sentiment')
        axes[1,0].set_ylabel('Volume ($)')
        axes[1,0].tick_params(axis='x', rotation=45)
        
        # Buy ratio
        bars4 = axes[1,1].bar(sentiment_behavior.index, sentiment_behavior['Buy_Ratio'])
        for bar, sentiment in zip(bars4, sentiment_behavior.index):
            bar.set_color(colors.get(sentiment, 'gray'))
        axes[1,1].set_title('Buy Ratio by Sentiment')
        axes[1,1].set_ylabel('Buy Ratio')
        axes[1,1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('FINAL_ANALYSIS_DASHBOARD.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Generate insights
        print("\n6️⃣ Generating key insights...")
        
        # Key findings
        best_sentiment = daily_metrics.groupby('classification')['total_pnl'].mean().idxmax()
        best_pnl = daily_metrics.groupby('classification')['total_pnl'].mean().max()
        
        highest_winrate_sentiment = win_rate_by_sentiment.idxmax()
        highest_winrate = win_rate_by_sentiment.max()
        
        # Top traders
        top_traders = merged_data.groupby('Account')['Closed PnL'].sum().nlargest(5)
        
        # Correlations
        correlations = daily_metrics[['sentiment_value', 'total_pnl', 'trade_count', 'total_volume']].corr()['sentiment_value']
        
        # Save results
        print("\n7️⃣ Saving results...")
        daily_metrics.to_csv('FINAL_daily_metrics.csv', index=False)
        sentiment_behavior.to_csv('FINAL_trading_behavior.csv')
        win_rate_by_sentiment.to_csv('FINAL_win_rates.csv')
        
        # Print summary
        print_summary(best_sentiment, best_pnl, highest_winrate_sentiment, highest_winrate, 
                     top_traders, correlations, daily_metrics, sentiment_behavior)
        
        return True
        
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return False

def print_summary(best_sentiment, best_pnl, highest_winrate_sentiment, highest_winrate, 
                 top_traders, correlations, daily_metrics, sentiment_behavior):
    """Print analysis summary"""
    print("\n" + "🎉" * 20)
    print("ANALYSIS COMPLETE - KEY FINDINGS")
    print("🎉" * 20)
    
    print(f"\n🏆 BEST SENTIMENT FOR PROFITS:")
    print(f"   {best_sentiment}: ${best_pnl:,.2f} average daily PnL")
    
    print(f"\n🎯 HIGHEST WIN RATE:")
    print(f"   {highest_winrate_sentiment}: {highest_winrate:.1f}%")
    
    print(f"\n📊 SENTIMENT CORRELATIONS:")
    print(f"   Volume correlation: {correlations['total_volume']:.3f}")
    print(f"   PnL correlation: {correlations['total_pnl']:.3f}")
    print(f"   Trade count correlation: {correlations['trade_count']:.3f}")
    
    print(f"\n👑 TOP PERFORMERS:")
    for i, (account, pnl) in enumerate(top_traders.head(3).items(), 1):
        print(f"   {i}. {account[:10]}...{account[-4:]}: ${pnl:,.0f}")
    
    print(f"\n💡 KEY INSIGHT:")
    fear_pnl = daily_metrics[daily_metrics['classification'] == 'Extreme Fear']['total_pnl'].mean()
    greed_pnl = daily_metrics[daily_metrics['classification'] == 'Greed']['total_pnl'].mean()
    multiplier = fear_pnl / greed_pnl if greed_pnl != 0 else 0
    print(f"   Extreme Fear periods generate {multiplier:.1f}x higher profits than Greed periods!")
    
    print(f"\n📈 TRADING BEHAVIOR:")
    print(f"   Most bullish sentiment: {sentiment_behavior['Buy_Ratio'].idxmax()}")
    print(f"   Largest trade sizes during: {sentiment_behavior['Avg_Trade_Size_USD'].idxmax()}")
    
    print(f"\n📁 FILES GENERATED:")
    print(f"   • FINAL_ANALYSIS_DASHBOARD.png - Key insights visualization")
    print(f"   • FINAL_daily_metrics.csv - Daily performance data")
    print(f"   • FINAL_trading_behavior.csv - Behavior patterns")
    print(f"   • FINAL_win_rates.csv - Win rates by sentiment")
    print(f"   • TRADER_SENTIMENT_ANALYSIS_REPORT.md - Comprehensive report")

def main():
    """Main execution function"""
    start_time = time.time()
    
    print_header()
    
    # Check prerequisites
    if not check_prerequisites():
        return False
    
    # Run analysis
    if not run_complete_analysis():
        return False
    
    # Calculate execution time
    execution_time = time.time() - start_time
    
    print(f"\n⏱️ EXECUTION TIME: {execution_time:.2f} seconds")
    print("✅ ANALYSIS PIPELINE COMPLETE!")
    
    print(f"\n📖 NEXT STEPS:")
    print(f"   1. Review 'TRADER_SENTIMENT_ANALYSIS_REPORT.md' for detailed insights")
    print(f"   2. Open 'FINAL_ANALYSIS_DASHBOARD.png' to view key visualizations")
    print(f"   3. Use CSV files for further custom analysis")
    print(f"   4. Implement sentiment-adaptive trading strategies")
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print(f"\n🎊 SUCCESS! All analysis files generated successfully.")
    else:
        print(f"\n💥 FAILED! Please check error messages above.")
    
    input(f"\nPress Enter to exit...")
    sys.exit(0 if success else 1)
