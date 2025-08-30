#!/usr/bin/env python3
"""
Trader Behavior Insights - Setup Script
Quick setup and verification for the trading sentiment analysis project
"""

import sys
import subprocess
import importlib
import os

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def install_requirements():
    """Install required packages"""
    print("\n📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install packages")
        return False

def check_required_packages():
    """Check if all required packages are available"""
    required_packages = [
        'pandas', 'numpy', 'matplotlib', 'seaborn'
    ]
    
    print("\n🔍 Checking required packages...")
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - MISSING")
            missing_packages.append(package)
    
    return len(missing_packages) == 0

def check_data_files():
    """Check if required data files exist"""
    required_files = [
        'historical_data.csv',
        'fear_greed_index.csv'
    ]
    
    print("\n📁 Checking data files...")
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            size_mb = os.path.getsize(file) / 1024 / 1024
            print(f"✅ {file} ({size_mb:.1f} MB)")
        else:
            print(f"❌ {file} - MISSING")
            missing_files.append(file)
    
    return len(missing_files) == 0

def verify_setup():
    """Run a quick verification test"""
    print("\n🧪 Running verification test...")
    try:
        import pandas as pd
        import numpy as np
        
        # Try to load data files
        historical_data = pd.read_csv('historical_data.csv', nrows=100)
        sentiment_data = pd.read_csv('fear_greed_index.csv', nrows=100)
        
        print(f"✅ Historical data sample loaded: {historical_data.shape}")
        print(f"✅ Sentiment data sample loaded: {sentiment_data.shape}")
        print("✅ Setup verification successful!")
        return True
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Trader Behavior Insights - Setup & Verification")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Check data files
    data_available = check_data_files()
    
    # Check packages
    packages_available = check_required_packages()
    
    # Install packages if missing
    if not packages_available:
        if input("\n❓ Install missing packages? (y/n): ").lower() == 'y':
            if not install_requirements():
                return False
        else:
            print("❌ Cannot proceed without required packages")
            return False
    
    # Verify setup
    if data_available and verify_setup():
        print("\n" + "=" * 60)
        print("🎉 SETUP COMPLETE!")
        print("\n📋 Next Steps:")
        print("1. Run 'python generate_summary_metrics.py' for quick analysis")
        print("2. Run 'python advanced_sentiment_analysis.py' for detailed insights")
        print("3. Check 'TRADER_SENTIMENT_ANALYSIS_REPORT.md' for full results")
        print("\n📊 Expected outputs:")
        print("• CSV files with processed metrics")
        print("• PNG visualizations of key insights")
        print("• Comprehensive analysis report")
        return True
    else:
        print("\n❌ Setup incomplete. Please resolve the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
