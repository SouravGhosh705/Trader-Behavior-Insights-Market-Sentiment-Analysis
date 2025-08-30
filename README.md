# 📊 Trader Behavior Insights: Market Sentiment Analysis

A comprehensive data science project analyzing the relationship between Bitcoin market sentiment (Fear & Greed Index) and trader performance using Hyperliquid historical trading data.

## 🎯 Project Overview

This project explores **211,224 trades** across **32 unique accounts** from 2023-2025, correlated with **2,644 daily sentiment readings** to uncover hidden patterns and deliver actionable trading insights.

<img width="1536" height="754" alt="Figure_1" src="https://github.com/user-attachments/assets/cbb27b1b-7e37-48ba-b95e-8db69790d173" />

<img width="4470" height="2954" alt="FINAL_ANALYSIS_DASHBOARD" src="https://github.com/user-attachments/assets/10467f9a-0890-49f6-94f5-7d2ca5bed7ab" />


### 🔥 **Key Discovery**
**Extreme Fear periods generate 4.7x higher daily profits ($52,794) compared to Greed periods ($11,302), despite having lower win rates!**

## 📁 Project Structure

```
Trader Behavior Insights/
├── README.md                              # This file
├── .gitignore                            # Git ignore rules
├── TRADER_SENTIMENT_ANALYSIS_REPORT.md   # Comprehensive analysis report
│
├── 📊 Data Files
│   ├── historical_data.csv              # Raw Hyperliquid trading data (47MB)
│   ├── fear_greed_index.csv             # Bitcoin Fear & Greed Index data
│   ├── daily_sentiment_metrics.csv      # Daily aggregated metrics
│   ├── sentiment_trading_behavior.csv   # Behavior patterns by sentiment
│   ├── sentiment_win_rates.csv          # Win rates by sentiment
│   └── merged_trading_sentiment_data.csv # Complete merged dataset
│
├── 🐍 Analysis Scripts
│   ├── trader_sentiment_analysis.py     # Initial data exploration
│   ├── advanced_sentiment_analysis.py   # Advanced pattern analysis
│   └── generate_summary_metrics.py      # Summary metrics generator
│
└── 📈 Visualizations
    ├── initial_analysis.png             # Basic data exploration charts
    ├── advanced_sentiment_analysis.png  # Detailed correlation analysis
    └── sentiment_summary_dashboard.png  # Key insights dashboard
```

## 🚀 Quick Start

### Prerequisites
```bash
pip install pandas numpy matplotlib seaborn
```

### Run Analysis
```bash
# Basic exploration
python trader_sentiment_analysis.py

# Advanced analysis with correlations
python advanced_sentiment_analysis.py

# Generate summary metrics and dashboard
python generate_summary_metrics.py
```

## 📊 Dataset Information

### 🏦 **Historical Trading Data (Hyperliquid)**
- **Records**: 211,224 trades
- **Accounts**: 32 unique traders
- **Date Range**: May 2023 - May 2025
- **Columns**: Account, Coin, Execution Price, Size, Side, Timestamp, PnL, etc.

### 😨😍 **Bitcoin Fear & Greed Index**
- **Records**: 2,644 daily readings
- **Date Range**: February 2018 - May 2025
- **Classifications**: Extreme Fear, Fear, Neutral, Greed, Extreme Greed
- **Scale**: 0-100 (0 = Extreme Fear, 100 = Extreme Greed)

## 🔍 Key Findings

### 💰 **Performance by Market Sentiment**

| Sentiment | Avg Daily PnL | Win Rate | Trade Volume | Buy Ratio |
|-----------|---------------|----------|--------------|-----------|
| **Extreme Fear** | **$52,794** | 76.22% | $8.18M | 51.1% |
| Extreme Greed | $23,817 | **89.17%** | $1.09M | 44.9% |
| Fear | $36,892 | 87.29% | $5.31M | 49.0% |
| Greed | $11,302 | 76.90% | $1.49M | 48.9% |
| Neutral | $19,297 | 82.39% | $2.69M | 50.3% |

### 🎯 **Critical Insights**

1. **📈 The Fear Advantage**: Extreme Fear periods show highest profitability despite lower win rates
2. **⚠️ Greed Trap**: Extreme Greed shows highest win rates but lowest overall profits  
3. **📊 Volume Inverse Correlation**: -0.26 correlation between sentiment and trading volume
4. **🏆 Elite Adaptation**: Top traders show sentiment-specific strategies

### 👑 **Top Performing Traders**
1. **0xb123...ed23**: $2.14M (Extreme Greed specialist)
2. **0x0833...9012**: $1.60M (Fear period expert)
3. **0xbaaa...7864**: $940K (Consistent performer)
4. **0x513b...4ff1**: $840K (Neutral/Fear focused)
5. **0xbee1...7aab**: $836K (Balanced approach)

## 🎯 Trading Strategy Framework

### 📊 **Sentiment-Adaptive Position Sizing**

```python
def get_position_multiplier(sentiment_value):
    if sentiment_value <= 25:      # Extreme Fear
        return 2.0                 # 200% position size
    elif sentiment_value <= 44:   # Fear  
        return 1.5                 # 150% position size
    elif sentiment_value <= 55:   # Neutral
        return 1.0                 # Standard position size
    elif sentiment_value <= 74:   # Greed
        return 0.75                # 75% position size
    else:                          # Extreme Greed
        return 0.5                 # 50% position size
```

### 🚨 **Trading Signals**

#### 🟢 **Strong Buy Signals**
- Sentiment < 25 (Extreme Fear) + High volume
- Fear → Greed transition
- Large trader accumulation during fear periods

#### 🔴 **Sell/Caution Signals**  
- Sentiment > 75 (Extreme Greed) + Low volume
- Greed → Fear transition warning
- Reduced position sizes recommended

## 📈 Visualizations

### 🎨 **Generated Charts**
- **Sentiment Distribution**: Market psychology over time
- **PnL vs Sentiment**: Performance correlation analysis
- **Volume Patterns**: Trading activity by sentiment
- **Win Rate Analysis**: Success rates across sentiment periods
- **Correlation Matrix**: Relationship between all variables

## 🔧 Technical Implementation

### 📋 **Key Metrics Calculated**
- Daily PnL by sentiment classification
- Win rates across sentiment periods  
- Trading volume correlations
- Position sizing patterns
- Trader performance rankings

### 🔍 **Analysis Methods**
- **Pearson Correlation**: Sentiment-performance relationships
- **Aggregation Analysis**: Daily and account-level metrics
- **Pattern Recognition**: Sentiment transition effects
- **Statistical Analysis**: Performance distributions and outliers

## 📊 Business Impact

### 💡 **Actionable Insights**
1. **Counter-intuitive strategy**: Be aggressive during fear, cautious during greed
2. **Position sizing optimization**: Adjust size based on sentiment levels  
3. **Timing optimization**: Monitor sentiment transitions for entry/exit points
4. **Risk management**: Different risk profiles for different sentiment periods

### 🎯 **Expected Outcomes**
- **Improved Risk-Adjusted Returns**: Better position sizing
- **Enhanced Market Timing**: Sentiment-based entry/exit strategies  
- **Reduced Emotional Trading**: Data-driven decision making
- **Competitive Advantage**: Counter-market positioning

## ⚠️ Risk Disclaimers

- **Past Performance Warning**: Historical patterns may not predict future results
- **Platform Limitation**: Analysis limited to Hyperliquid data
- **Market Evolution**: Crypto markets continuously evolving
- **Sentiment Lag**: Fear/Greed index may lag actual conditions

## 🛠️ Installation & Setup

### 1. **Clone Repository**
```bash
git clone <repository-url>
cd "Trader Behavior Insights"
```

### 2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

### 3. **Run Analysis**
```bash
python generate_summary_metrics.py
```

## 📚 Dependencies

```
pandas>=1.5.0
numpy>=1.21.0
matplotlib>=3.5.0
seaborn>=0.11.0
```

## 📈 Future Enhancements

- [ ] Real-time sentiment monitoring integration
- [ ] Additional cryptocurrency analysis
- [ ] Machine learning prediction models  
- [ ] API integration for live trading signals
- [ ] Multi-timeframe analysis (hourly, weekly)
- [ ] Social sentiment correlation analysis

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Contact

For questions about this analysis or collaboration opportunities:
- **Email**: [Your Email]
- **LinkedIn**: [Your LinkedIn]
- **GitHub**: [Your GitHub]

---

## 🎉 Results Summary

**This analysis successfully identified a counter-intuitive relationship between market sentiment and trading profitability, providing a quantitative foundation for building superior trading strategies in volatile crypto markets.**

**Key Takeaway**: Successful crypto trading requires going against market emotions - being aggressive when others are fearful and cautious when others are greedy.

---

*Analysis completed: August 30, 2025*  
*Data Period: May 2023 - May 2025*  
*Total Trades Analyzed: 211,224*
