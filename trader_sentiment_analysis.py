import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('default')
sns.set_palette("husl")

def load_and_explore_data():
    """Load and perform initial exploration of both datasets"""
    print("=== LOADING DATASETS ===")
    
    # Load historical trader data
    print("Loading historical trader data...")
    try:
        historical_data = pd.read_csv('historical_data.csv')
        print(f"Historical data shape: {historical_data.shape}")
        print(f"Historical data columns: {list(historical_data.columns)}")
        print("\nHistorical data sample:")
        print(historical_data.head())
        print("\nHistorical data info:")
        print(historical_data.info())
    except Exception as e:
        print(f"Error loading historical data: {e}")
        return None, None
    
    # Load fear & greed index data
    print("\n" + "="*50)
    print("Loading fear & greed index data...")
    try:
        sentiment_data = pd.read_csv('fear_greed_index.csv')
        print(f"Sentiment data shape: {sentiment_data.shape}")
        print(f"Sentiment data columns: {list(sentiment_data.columns)}")
        print("\nSentiment data sample:")
        print(sentiment_data.head())
        print("\nSentiment data info:")
        print(sentiment_data.info())
    except Exception as e:
        print(f"Error loading sentiment data: {e}")
        return None, None
    
    return historical_data, sentiment_data

def analyze_data_quality(historical_data, sentiment_data):
    """Analyze data quality and identify issues"""
    print("\n" + "="*50)
    print("=== DATA QUALITY ANALYSIS ===")
    
    # Historical data quality
    print("\nHistorical Data Quality:")
    print(f"Missing values:\n{historical_data.isnull().sum()}")
    print(f"\nDuplicate rows: {historical_data.duplicated().sum()}")
    
    # Check date range in historical data
    if 'Timestamp IST' in historical_data.columns:
        # Convert timestamp to datetime
        historical_data['datetime'] = pd.to_datetime(historical_data['Timestamp IST'], format='%d-%m-%Y %H:%M', errors='coerce')
        print(f"Historical data date range: {historical_data['datetime'].min()} to {historical_data['datetime'].max()}")
        print(f"Historical data with valid timestamps: {historical_data['datetime'].notna().sum()}")
    
    # Sentiment data quality
    print(f"\nSentiment Data Quality:")
    print(f"Missing values:\n{sentiment_data.isnull().sum()}")
    print(f"Duplicate rows: {sentiment_data.duplicated().sum()}")
    
    # Check date range in sentiment data
    if 'date' in sentiment_data.columns:
        sentiment_data['datetime'] = pd.to_datetime(sentiment_data['date'])
        print(f"Sentiment data date range: {sentiment_data['datetime'].min()} to {sentiment_data['datetime'].max()}")
    
    # Check sentiment classifications
    if 'classification' in sentiment_data.columns:
        print(f"\nSentiment classifications:")
        print(sentiment_data['classification'].value_counts())
    
    return historical_data, sentiment_data

def explore_trading_patterns(historical_data):
    """Explore basic trading patterns in the historical data"""
    print("\n" + "="*50)
    print("=== TRADING PATTERNS ANALYSIS ===")
    
    # Basic statistics
    if 'Side' in historical_data.columns:
        print(f"\nTrading sides distribution:")
        print(historical_data['Side'].value_counts())
    
    if 'Coin' in historical_data.columns:
        print(f"\nTop traded coins:")
        print(historical_data['Coin'].value_counts().head(10))
    
    if 'Size USD' in historical_data.columns:
        print(f"\nTrading volume statistics (USD):")
        print(historical_data['Size USD'].describe())
    
    if 'Closed PnL' in historical_data.columns:
        print(f"\nPnL statistics:")
        pnl_stats = historical_data['Closed PnL'].describe()
        print(pnl_stats)
        
        # Calculate win rate
        profitable_trades = historical_data[historical_data['Closed PnL'] > 0]
        total_closed_trades = historical_data[historical_data['Closed PnL'] != 0]
        if len(total_closed_trades) > 0:
            win_rate = len(profitable_trades) / len(total_closed_trades) * 100
            print(f"Win rate: {win_rate:.2f}%")
    
    # Account analysis
    if 'Account' in historical_data.columns:
        print(f"\nNumber of unique accounts: {historical_data['Account'].nunique()}")
        print(f"Top 5 most active accounts by trade count:")
        print(historical_data['Account'].value_counts().head())

def create_visualizations(historical_data, sentiment_data):
    """Create basic visualizations"""
    print("\n" + "="*50)
    print("=== CREATING VISUALIZATIONS ===")
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Trader Behavior and Market Sentiment Analysis', fontsize=16)
    
    # 1. Sentiment distribution
    if 'classification' in sentiment_data.columns:
        sentiment_counts = sentiment_data['classification'].value_counts()
        axes[0, 0].pie(sentiment_counts.values, labels=sentiment_counts.index, autopct='%1.1f%%')
        axes[0, 0].set_title('Market Sentiment Distribution')
    
    # 2. Trading volume over time (if we have datetime)
    if 'datetime' in historical_data.columns and 'Size USD' in historical_data.columns:
        daily_volume = historical_data.groupby(historical_data['datetime'].dt.date)['Size USD'].sum()
        axes[0, 1].plot(daily_volume.index, daily_volume.values)
        axes[0, 1].set_title('Daily Trading Volume (USD)')
        axes[0, 1].tick_params(axis='x', rotation=45)
    
    # 3. PnL distribution
    if 'Closed PnL' in historical_data.columns:
        pnl_data = historical_data[historical_data['Closed PnL'] != 0]['Closed PnL']
        axes[1, 0].hist(pnl_data, bins=50, alpha=0.7)
        axes[1, 0].set_title('PnL Distribution')
        axes[1, 0].set_xlabel('Closed PnL')
        axes[1, 0].set_ylabel('Frequency')
    
    # 4. Buy vs Sell distribution
    if 'Side' in historical_data.columns:
        side_counts = historical_data['Side'].value_counts()
        axes[1, 1].bar(side_counts.index, side_counts.values)
        axes[1, 1].set_title('Buy vs Sell Orders')
        axes[1, 1].set_ylabel('Count')
    
    plt.tight_layout()
    plt.savefig('initial_analysis.png', dpi=300, bbox_inches='tight')
    print("Visualizations saved as 'initial_analysis.png'")
    plt.show()

def main():
    """Main analysis function"""
    print("Starting Trader Behavior and Market Sentiment Analysis")
    print("="*60)
    
    # Load data
    historical_data, sentiment_data = load_and_explore_data()
    
    if historical_data is None or sentiment_data is None:
        print("Failed to load data. Exiting...")
        return
    
    # Analyze data quality
    historical_data, sentiment_data = analyze_data_quality(historical_data, sentiment_data)
    
    # Explore trading patterns
    explore_trading_patterns(historical_data)
    
    # Create visualizations
    create_visualizations(historical_data, sentiment_data)
    
    # Save processed data for further analysis
    print("\n" + "="*50)
    print("=== SAVING PROCESSED DATA ===")
    historical_data.to_csv('processed_historical_data.csv', index=False)
    sentiment_data.to_csv('processed_sentiment_data.csv', index=False)
    print("Processed data saved successfully!")

if __name__ == "__main__":
    main()
