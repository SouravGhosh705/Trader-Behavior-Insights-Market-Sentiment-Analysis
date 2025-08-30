import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Use non-interactive backend for matplotlib
plt.switch_backend('Agg')

def generate_summary_report():
    """Generate summary metrics and save results"""
    print("=== GENERATING SUMMARY METRICS ===")
    
    # Load datasets
    historical_data = pd.read_csv('historical_data.csv')
    sentiment_data = pd.read_csv('fear_greed_index.csv')
    
    # Prepare data
    historical_data['datetime'] = pd.to_datetime(historical_data['Timestamp IST'], 
                                               format='%d-%m-%Y %H:%M', errors='coerce')
    historical_data['date'] = historical_data['datetime'].dt.date
    
    sentiment_data['datetime'] = pd.to_datetime(sentiment_data['date'])
    sentiment_data['date'] = sentiment_data['datetime'].dt.date
    
    # Filter and merge
    sentiment_date_range = (sentiment_data['date'].min(), sentiment_data['date'].max())
    historical_data = historical_data[
        (historical_data['date'] >= sentiment_date_range[0]) & 
        (historical_data['date'] <= sentiment_date_range[1])
    ].copy()
    
    merged_data = historical_data.merge(
        sentiment_data[['date', 'value', 'classification']], 
        on='date', 
        how='left'
    )
    
    merged_data = merged_data.sort_values('datetime')
    merged_data['classification'] = merged_data['classification'].fillna(method='ffill')
    merged_data['value'] = merged_data['value'].fillna(method='ffill')
    
    # Calculate daily metrics
    daily_metrics = merged_data.groupby(['date', 'classification', 'value']).agg({
        'Closed PnL': ['sum', 'mean', 'count'],
        'Size USD': ['sum', 'mean'],
        'Fee': 'sum',
        'Account': 'nunique'
    }).reset_index()
    
    daily_metrics.columns = ['date', 'classification', 'sentiment_value', 
                           'total_pnl', 'avg_pnl', 'trade_count',
                           'total_volume', 'avg_volume', 'total_fees', 'unique_accounts']
    
    # Key metrics by sentiment
    print("\\n=== KEY METRICS BY SENTIMENT ===")
    sentiment_summary = daily_metrics.groupby('classification').agg({
        'total_pnl': ['mean', 'sum', 'std'],
        'trade_count': 'mean',
        'total_volume': 'mean'
    }).round(2)
    print(sentiment_summary)
    
    # Trading behavior patterns
    sentiment_behavior = merged_data.groupby('classification').agg({
        'Side': lambda x: (x == 'BUY').sum() / len(x),
        'Size USD': 'mean',
        'Closed PnL': 'mean'
    }).round(3)
    sentiment_behavior.columns = ['Buy_Ratio', 'Avg_Trade_Size_USD', 'Avg_PnL']
    
    print("\\n=== TRADING BEHAVIOR BY SENTIMENT ===")
    print(sentiment_behavior)
    
    # Win rates
    closed_trades = merged_data[merged_data['Closed PnL'] != 0]
    win_rate_by_sentiment = closed_trades.groupby('classification').apply(
        lambda x: (x['Closed PnL'] > 0).sum() / len(x) * 100
    ).round(2)
    
    print("\\n=== WIN RATES BY SENTIMENT ===")
    print(win_rate_by_sentiment)
    
    # Top traders
    top_traders = merged_data.groupby('Account')['Closed PnL'].sum().nlargest(5)
    print("\\n=== TOP 5 TRADERS BY PnL ===")
    for i, (account, pnl) in enumerate(top_traders.items(), 1):
        print(f"{i}. {account[:10]}...{account[-4:]}: ${pnl:,.2f}")
    
    # Correlations
    correlations = daily_metrics[['sentiment_value', 'total_pnl', 'trade_count', 'total_volume']].corr()['sentiment_value']
    print("\\n=== SENTIMENT CORRELATIONS ===")
    print(correlations)
    
    # Create summary visualization
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Trader Sentiment Analysis - Key Insights', fontsize=16)
    
    # 1. PnL by sentiment
    sentiment_pnl = daily_metrics.groupby('classification')['total_pnl'].mean()
    colors = {'Extreme Fear': 'red', 'Fear': 'orange', 'Neutral': 'yellow', 
              'Greed': 'lightgreen', 'Extreme Greed': 'green'}
    
    bars1 = axes[0,0].bar(sentiment_pnl.index, sentiment_pnl.values)
    for bar, sentiment in zip(bars1, sentiment_pnl.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    axes[0,0].set_title('Average Daily PnL by Sentiment')
    axes[0,0].set_ylabel('Average PnL ($)')
    axes[0,0].tick_params(axis='x', rotation=45)
    
    # 2. Win rates
    bars2 = axes[0,1].bar(win_rate_by_sentiment.index, win_rate_by_sentiment.values)
    for bar, sentiment in zip(bars2, win_rate_by_sentiment.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    axes[0,1].set_title('Win Rate by Sentiment')
    axes[0,1].set_ylabel('Win Rate (%)')
    axes[0,1].tick_params(axis='x', rotation=45)
    
    # 3. Trading volume
    sentiment_volume = daily_metrics.groupby('classification')['total_volume'].mean()
    bars3 = axes[1,0].bar(sentiment_volume.index, sentiment_volume.values)
    for bar, sentiment in zip(bars3, sentiment_volume.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    axes[1,0].set_title('Average Daily Volume by Sentiment')
    axes[1,0].set_ylabel('Volume ($)')
    axes[1,0].tick_params(axis='x', rotation=45)
    
    # 4. Buy ratio
    bars4 = axes[1,1].bar(sentiment_behavior.index, sentiment_behavior['Buy_Ratio'])
    for bar, sentiment in zip(bars4, sentiment_behavior.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    axes[1,1].set_title('Buy Ratio by Sentiment')
    axes[1,1].set_ylabel('Buy Ratio')
    axes[1,1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('sentiment_summary_dashboard.png', dpi=300, bbox_inches='tight')
    print("\\nSummary dashboard saved as 'sentiment_summary_dashboard.png'")
    
    # Save key results
    daily_metrics.to_csv('daily_sentiment_metrics.csv', index=False)
    sentiment_behavior.to_csv('sentiment_trading_behavior.csv')
    win_rate_by_sentiment.to_csv('sentiment_win_rates.csv')
    merged_data.to_csv('merged_trading_sentiment_data.csv', index=False)
    
    print("\\n=== ANALYSIS COMPLETE ===")
    print("Key files generated:")
    print("• daily_sentiment_metrics.csv - Daily aggregated metrics")
    print("• sentiment_trading_behavior.csv - Behavior patterns by sentiment")
    print("• sentiment_win_rates.csv - Win rates by sentiment")
    print("• merged_trading_sentiment_data.csv - Complete merged dataset")
    print("• sentiment_summary_dashboard.png - Key insights visualization")
    
    return daily_metrics, sentiment_behavior, win_rate_by_sentiment

if __name__ == "__main__":
    daily_metrics, sentiment_behavior, win_rate_by_sentiment = generate_summary_report()
