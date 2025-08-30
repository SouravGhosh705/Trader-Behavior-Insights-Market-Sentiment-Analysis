# Trader Behavior Insights - Configuration
# Customize analysis parameters and settings

# ===============================================
# DATA CONFIGURATION
# ===============================================

# Input file paths
HISTORICAL_DATA_FILE = 'historical_data.csv'
SENTIMENT_DATA_FILE = 'fear_greed_index.csv'

# Output file paths
OUTPUT_DIR = '.'
MERGED_DATA_FILE = 'merged_trading_sentiment_data.csv'
DAILY_METRICS_FILE = 'daily_sentiment_metrics.csv'
ACCOUNT_METRICS_FILE = 'account_sentiment_metrics.csv'

# ===============================================
# ANALYSIS PARAMETERS
# ===============================================

# Sentiment thresholds
SENTIMENT_THRESHOLDS = {
    'extreme_fear_max': 25,
    'fear_max': 44, 
    'neutral_max': 55,
    'greed_max': 74,
    'extreme_greed_min': 75
}

# Trading analysis parameters
LARGE_TRADE_PERCENTILE = 0.9  # Top 10% of trades by volume
MIN_TRADE_SIZE_USD = 10        # Minimum trade size to include
TOP_TRADERS_COUNT = 5          # Number of top traders to analyze

# Date filtering
DATE_FORMAT = '%d-%m-%Y %H:%M'  # Format for parsing timestamps
MIN_DATE = None                 # Set to filter data from specific date
MAX_DATE = None                 # Set to filter data until specific date

# ===============================================
# VISUALIZATION SETTINGS
# ===============================================

# Plot settings
FIGURE_SIZE = (15, 10)
DPI = 300
PLOT_STYLE = 'default'
COLOR_PALETTE = 'husl'

# Sentiment colors for visualizations
SENTIMENT_COLORS = {
    'Extreme Fear': '#FF0000',    # Red
    'Fear': '#FF8C00',           # Orange  
    'Neutral': '#FFD700',        # Yellow
    'Greed': '#90EE90',          # Light Green
    'Extreme Greed': '#008000'   # Green
}

# Chart export settings
SAVE_PLOTS = True
PLOT_FORMAT = 'png'
PLOT_QUALITY = 'high'

# ===============================================
# PERFORMANCE METRICS
# ===============================================

# PnL calculation settings
INCLUDE_FEES_IN_PNL = True
MIN_PNL_FOR_ANALYSIS = -1000000  # Minimum PnL to include (filter outliers)
MAX_PNL_FOR_ANALYSIS = 1000000   # Maximum PnL to include (filter outliers)

# Win rate calculation
MIN_TRADES_FOR_WINRATE = 10     # Minimum trades needed to calculate win rate
PROFITABLE_THRESHOLD = 0.01     # Minimum profit to consider a trade profitable

# Volume analysis
VOLUME_OUTLIER_THRESHOLD = 0.99  # Remove top 1% volume outliers

# ===============================================
# REPORTING SETTINGS
# ===============================================

# Report generation
GENERATE_DETAILED_REPORT = True
INCLUDE_TRADER_DETAILS = True
INCLUDE_VISUALIZATIONS = True

# Console output settings
VERBOSE_OUTPUT = True
DECIMAL_PLACES = 2

# ===============================================
# ADVANCED ANALYSIS
# ===============================================

# Correlation analysis
CORRELATION_METHOD = 'pearson'  # Options: 'pearson', 'spearman', 'kendall'
CORRELATION_THRESHOLD = 0.1     # Minimum correlation to highlight

# Statistical significance
CONFIDENCE_LEVEL = 0.95
ALPHA = 0.05

# Time series analysis
ROLLING_WINDOW_DAYS = 7         # Rolling average window
TREND_ANALYSIS_ENABLED = True

# ===============================================
# TRADING STRATEGY PARAMETERS
# ===============================================

# Position sizing multipliers based on sentiment
POSITION_MULTIPLIERS = {
    'extreme_fear': 2.0,
    'fear': 1.5,
    'neutral': 1.0,
    'greed': 0.75,
    'extreme_greed': 0.5
}

# Risk management
MAX_POSITION_SIZE_MULTIPLIER = 3.0
MIN_POSITION_SIZE_MULTIPLIER = 0.25

# Signal generation
ENABLE_ALERTS = True
ALERT_THRESHOLD_CHANGE = 20     # Alert if sentiment changes by this amount

# ===============================================
# DATA VALIDATION
# ===============================================

# Data quality checks
CHECK_DUPLICATES = True
CHECK_MISSING_VALUES = True
CHECK_DATE_CONSISTENCY = True
CHECK_NUMERIC_RANGES = True

# Outlier detection
OUTLIER_METHOD = 'iqr'          # Options: 'iqr', 'zscore', 'isolation_forest'
OUTLIER_THRESHOLD = 3.0

# ===============================================
# PERFORMANCE OPTIMIZATION
# ===============================================

# Memory management
CHUNK_SIZE = 10000              # Process data in chunks if memory limited
LOW_MEMORY_MODE = False         # Enable for large datasets

# Parallel processing
USE_MULTIPROCESSING = False     # Enable for faster processing
N_JOBS = -1                     # Number of parallel jobs (-1 = all cores)

# ===============================================
# DEBUGGING & LOGGING
# ===============================================

# Debug settings
DEBUG_MODE = False
LOG_LEVEL = 'INFO'              # Options: 'DEBUG', 'INFO', 'WARNING', 'ERROR'
SAVE_INTERMEDIATE_RESULTS = True

# Error handling
CONTINUE_ON_ERROR = True
ERROR_LOG_FILE = 'analysis_errors.log'

# ===============================================
# HELPER FUNCTIONS
# ===============================================

def get_sentiment_category(sentiment_value):
    """Convert sentiment value to category"""
    if sentiment_value <= SENTIMENT_THRESHOLDS['extreme_fear_max']:
        return 'Extreme Fear'
    elif sentiment_value <= SENTIMENT_THRESHOLDS['fear_max']:
        return 'Fear'
    elif sentiment_value <= SENTIMENT_THRESHOLDS['neutral_max']:
        return 'Neutral'
    elif sentiment_value <= SENTIMENT_THRESHOLDS['greed_max']:
        return 'Greed'
    else:
        return 'Extreme Greed'

def get_position_multiplier(sentiment_value):
    """Get position size multiplier based on sentiment"""
    category = get_sentiment_category(sentiment_value).lower().replace(' ', '_')
    return POSITION_MULTIPLIERS.get(category, 1.0)

def validate_config():
    """Validate configuration settings"""
    errors = []
    
    # Check thresholds are in order
    thresholds = list(SENTIMENT_THRESHOLDS.values())
    if not all(thresholds[i] <= thresholds[i+1] for i in range(len(thresholds)-1)):
        errors.append("Sentiment thresholds must be in ascending order")
    
    # Check multipliers are positive
    if any(v <= 0 for v in POSITION_MULTIPLIERS.values()):
        errors.append("Position multipliers must be positive")
    
    return errors

if __name__ == "__main__":
    errors = validate_config()
    if errors:
        print("❌ Configuration errors:")
        for error in errors:
            print(f"  • {error}")
    else:
        print("✅ Configuration valid")
