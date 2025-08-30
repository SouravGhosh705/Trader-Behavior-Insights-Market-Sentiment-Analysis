import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.switch_backend('Agg')  # Use non-interactive backend
plt.style.use('default')
sns.set_palette("husl")

def load_and_prepare_data():
    """Load both datasets and prepare for analysis"""
    print("=== LOADING AND PREPARING DATA ===")
    
    # Load datasets
    historical_data = pd.read_csv('historical_data.csv')
    sentiment_data = pd.read_csv('fear_greed_index.csv')
    
    # Prepare historical data
    historical_data['datetime'] = pd.to_datetime(historical_data['Timestamp IST'], 
                                               format='%d-%m-%Y %H:%M', errors='coerce')
    historical_data['date'] = historical_data['datetime'].dt.date
    
    # Prepare sentiment data
    sentiment_data['datetime'] = pd.to_datetime(sentiment_data['date'])
    sentiment_data['date'] = sentiment_data['datetime'].dt.date
    
    # Filter historical data to overlapping period with sentiment data
    sentiment_date_range = (sentiment_data['date'].min(), sentiment_data['date'].max())
    historical_data = historical_data[
        (historical_data['date'] >= sentiment_date_range[0]) & 
        (historical_data['date'] <= sentiment_date_range[1])
    ].copy()
    
    print(f"Historical data after filtering: {historical_data.shape}")
    print(f"Date range overlap: {historical_data['date'].min()} to {historical_data['date'].max()}")
    
    return historical_data, sentiment_data

def merge_datasets(historical_data, sentiment_data):
    """Merge trading data with sentiment data"""
    print("\n=== MERGING DATASETS ===")
    
    # Merge on date
    merged_data = historical_data.merge(
        sentiment_data[['date', 'value', 'classification']], 
        on='date', 
        how='left'
    )
    
    print(f"Merged data shape: {merged_data.shape}")
    print(f"Records with sentiment data: {merged_data['classification'].notna().sum()}")
    
    # Fill missing sentiment data with forward fill for consecutive trading days
    merged_data = merged_data.sort_values('datetime')
    merged_data['classification'] = merged_data['classification'].fillna(method='ffill')
    merged_data['value'] = merged_data['value'].fillna(method='ffill')
    
    print(f"Records after filling missing sentiment: {merged_data['classification'].notna().sum()}")
    
    return merged_data

def calculate_performance_metrics(merged_data):
    """Calculate various performance metrics for analysis"""
    print("\n=== CALCULATING PERFORMANCE METRICS ===")
    
    # Daily aggregated metrics
    daily_metrics = merged_data.groupby(['date', 'classification', 'value']).agg({
        'Closed PnL': ['sum', 'mean', 'count'],
        'Size USD': ['sum', 'mean'],
        'Fee': 'sum',
        'Account': 'nunique'
    }).reset_index()
    
    # Flatten column names
    daily_metrics.columns = ['date', 'classification', 'sentiment_value', 
                           'total_pnl', 'avg_pnl', 'trade_count',
                           'total_volume', 'avg_volume', 'total_fees', 'unique_accounts']
    
    # Calculate additional metrics
    daily_metrics['net_profit'] = daily_metrics['total_pnl'] - daily_metrics['total_fees']
    daily_metrics['profit_per_trade'] = daily_metrics['total_pnl'] / daily_metrics['trade_count']
    daily_metrics['volume_per_account'] = daily_metrics['total_volume'] / daily_metrics['unique_accounts']
    
    # Account-level metrics by sentiment
    account_sentiment_metrics = merged_data.groupby(['Account', 'classification']).agg({
        'Closed PnL': ['sum', 'mean', 'count'],
        'Size USD': ['sum', 'mean'],
        'Side': lambda x: (x == 'BUY').sum() / len(x)  # Buy ratio
    }).reset_index()
    
    # Flatten column names
    account_sentiment_metrics.columns = ['Account', 'classification', 
                                       'total_pnl', 'avg_pnl', 'trade_count',
                                       'total_volume', 'avg_volume', 'buy_ratio']
    
    return daily_metrics, account_sentiment_metrics

def analyze_sentiment_trading_relationship(daily_metrics, merged_data):
    """Analyze the relationship between sentiment and trading performance"""
    print("\n=== SENTIMENT-TRADING RELATIONSHIP ANALYSIS ===")
    
    # Performance by sentiment classification
    sentiment_performance = daily_metrics.groupby('classification').agg({
        'total_pnl': ['mean', 'std', 'sum'],
        'trade_count': ['mean', 'sum'],
        'total_volume': ['mean', 'sum'],
        'profit_per_trade': 'mean',
        'unique_accounts': 'mean'
    }).round(2)
    
    print("Performance by Sentiment Classification:")
    print(sentiment_performance)
    
    # Correlation analysis
    print("\nCorrelation between sentiment value and trading metrics:")
    sentiment_correlations = daily_metrics[['sentiment_value', 'total_pnl', 'trade_count', 
                                          'total_volume', 'profit_per_trade']].corr()['sentiment_value'].sort_values(ascending=False)
    print(sentiment_correlations)
    
    # Best and worst performing days by sentiment
    print("\nTop 5 most profitable days by sentiment:")
    top_days = daily_metrics.nlargest(5, 'total_pnl')[['date', 'classification', 'sentiment_value', 'total_pnl', 'trade_count']]
    print(top_days)
    
    print("\nTop 5 least profitable days by sentiment:")
    worst_days = daily_metrics.nsmallest(5, 'total_pnl')[['date', 'classification', 'sentiment_value', 'total_pnl', 'trade_count']]
    print(worst_days)
    
    return sentiment_performance

def analyze_trading_behavior_patterns(merged_data):
    """Analyze specific trading behavior patterns during different sentiment periods"""
    print("\n=== TRADING BEHAVIOR PATTERNS ===")
    
    # Buy/Sell ratio by sentiment
    sentiment_behavior = merged_data.groupby('classification').agg({
        'Side': lambda x: (x == 'BUY').sum() / len(x),
        'Size USD': 'mean',
        'Execution Price': 'mean',
        'Closed PnL': 'mean'
    }).round(3)
    sentiment_behavior.columns = ['Buy_Ratio', 'Avg_Trade_Size_USD', 'Avg_Execution_Price', 'Avg_PnL']
    
    print("Trading Behavior by Sentiment:")
    print(sentiment_behavior)
    
    # Risk-taking behavior (large trades) by sentiment
    # Define large trades as top 10% by volume
    large_trade_threshold = merged_data['Size USD'].quantile(0.9)
    large_trades = merged_data[merged_data['Size USD'] >= large_trade_threshold]
    
    print(f"\nLarge trades analysis (>${large_trade_threshold:,.0f}+ trades):")
    large_trade_sentiment = large_trades.groupby('classification').agg({
        'Size USD': ['count', 'mean'],
        'Closed PnL': 'mean'
    }).round(2)
    print(large_trade_sentiment)
    
    # Win rate by sentiment
    closed_trades = merged_data[merged_data['Closed PnL'] != 0]
    win_rate_by_sentiment = closed_trades.groupby('classification').apply(
        lambda x: (x['Closed PnL'] > 0).sum() / len(x) * 100
    ).round(2)
    
    print(f"\nWin Rate by Sentiment:")
    print(win_rate_by_sentiment)
    
    return sentiment_behavior, large_trade_sentiment, win_rate_by_sentiment

def create_advanced_visualizations(daily_metrics, merged_data, sentiment_behavior, win_rate_by_sentiment):
    """Create comprehensive visualizations"""
    print("\n=== CREATING ADVANCED VISUALIZATIONS ===")
    
    # Create a large figure with multiple subplots
    fig = plt.figure(figsize=(20, 16))
    
    # 1. Daily PnL vs Sentiment Value
    ax1 = plt.subplot(3, 3, 1)
    scatter = ax1.scatter(daily_metrics['sentiment_value'], daily_metrics['total_pnl'], 
                         c=daily_metrics['sentiment_value'], cmap='RdYlGn', alpha=0.6)
    ax1.set_xlabel('Sentiment Value')
    ax1.set_ylabel('Daily Total PnL')
    ax1.set_title('Daily PnL vs Sentiment Value')
    plt.colorbar(scatter, ax=ax1)
    
    # 2. PnL by Sentiment Classification
    ax2 = plt.subplot(3, 3, 2)
    sentiment_pnl = daily_metrics.groupby('classification')['total_pnl'].mean()
    bars = ax2.bar(sentiment_pnl.index, sentiment_pnl.values)
    ax2.set_title('Average Daily PnL by Sentiment')
    ax2.set_ylabel('Average PnL')
    plt.xticks(rotation=45)
    
    # Color bars based on sentiment
    colors = {'Extreme Fear': 'red', 'Fear': 'orange', 'Neutral': 'yellow', 
              'Greed': 'lightgreen', 'Extreme Greed': 'green'}
    for bar, sentiment in zip(bars, sentiment_pnl.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    
    # 3. Trading Volume by Sentiment
    ax3 = plt.subplot(3, 3, 3)
    sentiment_volume = daily_metrics.groupby('classification')['total_volume'].mean()
    bars = ax3.bar(sentiment_volume.index, sentiment_volume.values)
    ax3.set_title('Average Daily Volume by Sentiment')
    ax3.set_ylabel('Average Volume (USD)')
    plt.xticks(rotation=45)
    
    for bar, sentiment in zip(bars, sentiment_volume.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    
    # 4. Win Rate by Sentiment
    ax4 = plt.subplot(3, 3, 4)
    bars = ax4.bar(win_rate_by_sentiment.index, win_rate_by_sentiment.values)
    ax4.set_title('Win Rate by Sentiment')
    ax4.set_ylabel('Win Rate (%)')
    plt.xticks(rotation=45)
    
    for bar, sentiment in zip(bars, win_rate_by_sentiment.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    
    # 5. Buy Ratio by Sentiment
    ax5 = plt.subplot(3, 3, 5)
    bars = ax5.bar(sentiment_behavior.index, sentiment_behavior['Buy_Ratio'])
    ax5.set_title('Buy Ratio by Sentiment')
    ax5.set_ylabel('Buy Ratio')
    plt.xticks(rotation=45)
    
    for bar, sentiment in zip(bars, sentiment_behavior.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    
    # 6. Sentiment over time
    ax6 = plt.subplot(3, 3, 6)
    sentiment_timeline = daily_metrics.groupby('date')['sentiment_value'].first()
    ax6.plot(sentiment_timeline.index, sentiment_timeline.values, alpha=0.7)
    ax6.set_title('Sentiment Value Over Time')
    ax6.set_ylabel('Sentiment Value')
    plt.xticks(rotation=45)
    
    # 7. PnL distribution by sentiment (box plot)
    ax7 = plt.subplot(3, 3, 7)
    closed_trades = merged_data[merged_data['Closed PnL'] != 0]
    sns.boxplot(data=closed_trades, x='classification', y='Closed PnL', ax=ax7)
    ax7.set_title('PnL Distribution by Sentiment')
    ax7.set_ylabel('Closed PnL')
    plt.xticks(rotation=45)
    
    # 8. Trade frequency by sentiment
    ax8 = plt.subplot(3, 3, 8)
    trade_freq = daily_metrics.groupby('classification')['trade_count'].mean()
    bars = ax8.bar(trade_freq.index, trade_freq.values)
    ax8.set_title('Average Daily Trade Count by Sentiment')
    ax8.set_ylabel('Average Trade Count')
    plt.xticks(rotation=45)
    
    for bar, sentiment in zip(bars, trade_freq.index):
        bar.set_color(colors.get(sentiment, 'gray'))
    
    # 9. Correlation heatmap
    ax9 = plt.subplot(3, 3, 9)
    corr_data = daily_metrics[['sentiment_value', 'total_pnl', 'trade_count', 
                              'total_volume', 'profit_per_trade', 'unique_accounts']].corr()
    sns.heatmap(corr_data, annot=True, cmap='coolwarm', center=0, ax=ax9)
    ax9.set_title('Correlation Matrix')
    
    plt.tight_layout()
    plt.savefig('advanced_sentiment_analysis.png', dpi=300, bbox_inches='tight')
    print("Advanced visualizations saved as 'advanced_sentiment_analysis.png'")
    plt.close()

def find_trading_opportunities(daily_metrics, merged_data):
    """Identify potential trading opportunities based on sentiment patterns"""
    print("\n=== TRADING OPPORTUNITY ANALYSIS ===")
    
    # Find sentiment transitions that led to profitable periods
    daily_metrics = daily_metrics.sort_values('date')
    daily_metrics['prev_sentiment'] = daily_metrics['classification'].shift(1)
    daily_metrics['sentiment_change'] = daily_metrics['classification'] != daily_metrics['prev_sentiment']
    
    # Analyze performance after sentiment changes
    sentiment_transitions = daily_metrics[daily_metrics['sentiment_change'] == True].copy()
    
    print("Performance after sentiment transitions:")
    transition_performance = sentiment_transitions.groupby(['prev_sentiment', 'classification']).agg({
        'total_pnl': 'mean',
        'trade_count': 'mean',
        'total_volume': 'mean'
    }).round(2)
    print(transition_performance)
    
    # Find best performing sentiment periods
    best_sentiment_days = daily_metrics.nlargest(10, 'total_pnl')
    print(f"\nBest performing days sentiment distribution:")
    print(best_sentiment_days['classification'].value_counts())
    
    # Analyze trader behavior during extreme sentiment
    extreme_fear_data = merged_data[merged_data['classification'] == 'Extreme Fear']
    extreme_greed_data = merged_data[merged_data['classification'] == 'Extreme Greed']
    
    print(f"\nExtreme Fear Trading Analysis:")
    if len(extreme_fear_data) > 0:
        print(f"Average PnL: ${extreme_fear_data['Closed PnL'].mean():.2f}")
        print(f"Buy ratio: {(extreme_fear_data['Side'] == 'BUY').mean():.2%}")
        print(f"Average trade size: ${extreme_fear_data['Size USD'].mean():.2f}")
    
    print(f"\nExtreme Greed Trading Analysis:")
    if len(extreme_greed_data) > 0:
        print(f"Average PnL: ${extreme_greed_data['Closed PnL'].mean():.2f}")
        print(f"Buy ratio: {(extreme_greed_data['Side'] == 'BUY').mean():.2%}")
        print(f"Average trade size: ${extreme_greed_data['Size USD'].mean():.2f}")

def analyze_top_traders(merged_data):
    """Analyze performance of top traders across different sentiment periods"""
    print("\n=== TOP TRADER ANALYSIS ===")
    
    # Get top 5 traders by total PnL
    top_traders = merged_data.groupby('Account')['Closed PnL'].sum().nlargest(5)
    print("Top 5 Traders by Total PnL:")
    print(top_traders)
    
    # Analyze their performance across sentiment
    top_trader_accounts = top_traders.index.tolist()
    top_trader_data = merged_data[merged_data['Account'].isin(top_trader_accounts)]
    
    trader_sentiment_performance = top_trader_data.groupby(['Account', 'classification']).agg({
        'Closed PnL': ['sum', 'mean', 'count'],
        'Size USD': 'mean'
    }).round(2)
    
    print("\nTop Traders Performance by Sentiment:")
    print(trader_sentiment_performance)
    
    return top_trader_data

def generate_trading_insights(daily_metrics, sentiment_behavior, win_rate_by_sentiment):
    """Generate actionable trading insights"""
    print("\n" + "="*60)
    print("=== TRADING INSIGHTS & RECOMMENDATIONS ===")
    
    # Key insights
    insights = []
    
    # 1. Best sentiment for trading
    best_sentiment = daily_metrics.groupby('classification')['total_pnl'].mean().idxmax()
    best_pnl = daily_metrics.groupby('classification')['total_pnl'].mean().max()
    insights.append(f"• Best sentiment for profitability: {best_sentiment} (avg daily PnL: ${best_pnl:.2f})")
    
    # 2. Highest win rate sentiment
    highest_winrate_sentiment = win_rate_by_sentiment.idxmax()
    highest_winrate = win_rate_by_sentiment.max()
    insights.append(f"• Highest win rate during: {highest_winrate_sentiment} ({highest_winrate:.1f}%)")
    
    # 3. Volume patterns
    highest_volume_sentiment = daily_metrics.groupby('classification')['total_volume'].mean().idxmax()
    insights.append(f"• Highest trading activity during: {highest_volume_sentiment}")
    
    # 4. Buy/Sell patterns
    most_bullish_sentiment = sentiment_behavior['Buy_Ratio'].idxmax()
    most_bearish_sentiment = sentiment_behavior['Buy_Ratio'].idxmin()
    insights.append(f"• Most bullish trading (highest buy ratio): {most_bullish_sentiment}")
    insights.append(f"• Most bearish trading (lowest buy ratio): {most_bearish_sentiment}")
    
    # 5. Risk patterns
    highest_avg_trade = sentiment_behavior['Avg_Trade_Size_USD'].idxmax()
    insights.append(f"• Largest average trade sizes during: {highest_avg_trade}")
    
    print("\nKEY INSIGHTS:")
    for insight in insights:
        print(insight)
    
    # Strategic recommendations
    print("\nSTRATEGIC RECOMMENDATIONS:")
    print("• Monitor sentiment transitions - significant changes may indicate opportunity")
    print("• Consider position sizing based on sentiment levels")
    print("• Extreme sentiment periods show different risk/reward profiles")
    print("• Top traders show consistent profitability across sentiment periods")
    
    return insights

def main():
    """Main analysis pipeline"""
    print("Advanced Trader Behavior and Market Sentiment Analysis")
    print("="*60)
    
    # Load and prepare data
    historical_data, sentiment_data = load_and_prepare_data()
    
    # Merge datasets
    merged_data = merge_datasets(historical_data, sentiment_data)
    
    # Calculate performance metrics
    daily_metrics, account_sentiment_metrics = calculate_performance_metrics(merged_data)
    
    # Analyze sentiment-trading relationship
    sentiment_performance = analyze_sentiment_trading_relationship(daily_metrics, merged_data)
    
    # Analyze trading behavior patterns
    sentiment_behavior, large_trade_sentiment, win_rate_by_sentiment = analyze_trading_behavior_patterns(merged_data)
    
    # Analyze top traders
    top_trader_data = analyze_top_traders(merged_data)
    
    # Create advanced visualizations
    create_advanced_visualizations(daily_metrics, merged_data, sentiment_behavior, win_rate_by_sentiment)
    
    # Generate insights
    insights = generate_trading_insights(daily_metrics, sentiment_behavior, win_rate_by_sentiment)
    
    # Save results
    print("\n=== SAVING RESULTS ===")
    daily_metrics.to_csv('daily_sentiment_metrics.csv', index=False)
    account_sentiment_metrics.to_csv('account_sentiment_metrics.csv', index=False)
    merged_data.to_csv('merged_trading_sentiment_data.csv', index=False)
    
    print("Analysis complete! Results saved to CSV files.")
    
    return merged_data, daily_metrics, insights

if __name__ == "__main__":
    merged_data, daily_metrics, insights = main()
