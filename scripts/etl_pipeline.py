"""
ETL Pipeline for Mutual Fund NAV Data
Fetches live NAV data from MFAPI, validates, and loads into SQLite database.
"""

import os
import sys
import sqlite3
import pandas as pd
import requests
import time
from pathlib import Path
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/etl_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create logs directory if it doesn't exist
Path('logs').mkdir(exist_ok=True)

# Configuration
API_URL = "https://api.mfapi.in/mf/{scheme_code}"
FUNDS = [
    ("HDFC Top 100 Direct", 125497),
    ("SBI Bluechip", 119551),
    ("ICICI Bluechip", 120503),
    ("Nippon Large Cap", 118632),
    ("Axis Bluechip", 119092),
    ("Kotak Bluechip", 120841),
]

RAW_DATA_DIR = Path("data/raw")
PROCESSED_DATA_DIR = Path("data/processed")
DB_DIR = Path("data/db")
DB_PATH = DB_DIR / "bluestock_mf.db"

# Create directories
for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, DB_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


class ETLPipeline:
    """
    ETL Pipeline for Mutual Fund NAV Data
    """
    
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.connection = None
        self.dataframes = {}
        
    def connect_db(self):
        """Connect to SQLite database"""
        try:
            self.connection = sqlite3.connect(str(self.db_path))
            logger.info(f"✅ Connected to database: {self.db_path}")
            return self.connection
        except sqlite3.Error as e:
            logger.error(f"❌ Database connection error: {e}")
            raise
    
    def close_db(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("✅ Database connection closed")
    
    def create_schema(self):
        """Create database schema if it doesn't exist"""
        cursor = self.connection.cursor()
        
        schema_sql = """
        -- NAV History Table
        CREATE TABLE IF NOT EXISTS nav_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            scheme_code INTEGER NOT NULL,
            fund_name TEXT NOT NULL,
            nav REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(date, scheme_code)
        );
        
        -- Fund Master Table
        CREATE TABLE IF NOT EXISTS fund_master (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheme_code INTEGER UNIQUE NOT NULL,
            fund_name TEXT NOT NULL,
            fund_house TEXT,
            category TEXT,
            sub_category TEXT,
            aum_crore REAL,
            expense_ratio REAL,
            inception_date TEXT,
            risk_grade TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        -- Performance Metrics Table
        CREATE TABLE IF NOT EXISTS performance_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheme_code INTEGER NOT NULL,
            fund_name TEXT NOT NULL,
            returns_1yr REAL,
            returns_3yr REAL,
            returns_5yr REAL,
            cagr_3yr REAL,
            sharpe_ratio REAL,
            beta REAL,
            var_95 REAL,
            max_drawdown REAL,
            calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (scheme_code) REFERENCES fund_master(scheme_code)
        );
        
        -- Indexes
        CREATE INDEX IF NOT EXISTS idx_nav_history_date ON nav_history(date);
        CREATE INDEX IF NOT EXISTS idx_nav_history_scheme ON nav_history(scheme_code);
        CREATE INDEX IF NOT EXISTS idx_fund_master_code ON fund_master(scheme_code);
        """
        
        try:
            cursor.executescript(schema_sql)
            self.connection.commit()
            logger.info("✅ Database schema created successfully")
        except sqlite3.Error as e:
            logger.error(f"❌ Schema creation error: {e}")
            raise
    
    def fetch_nav_data(self, scheme_code):
        """Fetch NAV data from MFAPI"""
        url = API_URL.format(scheme_code=scheme_code)
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"❌ API fetch failed for scheme {scheme_code}: {e}")
            return None
    
    def process_nav_data(self, data, fund_name, scheme_code):
        """Convert API JSON response to DataFrame"""
        if not data:
            return None
        
        try:
            df_list = []
            for entry in data:
                df_list.append({
                    'date': entry.get('date'),
                    'scheme_code': scheme_code,
                    'fund_name': fund_name,
                    'nav': float(entry.get('nav', 0))
                })
            
            df = pd.DataFrame(df_list)
            df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y')
            df = df.sort_values('date')
            
            return df
        except Exception as e:
            logger.error(f"❌ Data processing error for {fund_name}: {e}")
            return None
    
    def validate_nav_data(self, df):
        """Validate NAV data quality"""
        validations = {
            'missing_values': df.isnull().sum().sum(),
            'duplicates': df.duplicated().sum(),
            'negative_nav': (df['nav'] < 0).sum(),
            'zero_nav': (df['nav'] == 0).sum(),
            'nav_range': (df['nav'].min(), df['nav'].max()),
            'record_count': len(df)
        }
        
        issues = []
        if validations['missing_values'] > 0:
            issues.append(f"Missing values: {validations['missing_values']}")
        if validations['duplicates'] > 0:
            issues.append(f"Duplicates: {validations['duplicates']}")
        if validations['negative_nav'] > 0:
            issues.append(f"Negative NAV values: {validations['negative_nav']}")
        if validations['zero_nav'] > 0:
            issues.append(f"Zero NAV values: {validations['zero_nav']}")
        
        return validations, issues
    
    def extract(self):
        """Extract phase: Fetch data from API"""
        logger.info("=" * 80)
        logger.info("📥 EXTRACT PHASE: Fetching NAV data from MFAPI")
        logger.info("=" * 80)
        
        for fund_name, scheme_code in FUNDS:
            logger.info(f"\n📊 Fetching {fund_name} (Code: {scheme_code})")
            
            # Fetch data
            api_data = self.fetch_nav_data(scheme_code)
            if not api_data:
                logger.warning(f"⚠️  Skipping {fund_name} - no data returned")
                continue
            
            # Process to DataFrame
            df = self.process_nav_data(api_data, fund_name, scheme_code)
            if df is None or len(df) == 0:
                logger.warning(f"⚠️  Skipping {fund_name} - processing failed")
                continue
            
            self.dataframes[scheme_code] = {
                'fund_name': fund_name,
                'dataframe': df,
                'record_count': len(df)
            }
            
            logger.info(f"✅ {fund_name}: {len(df)} records fetched")
            
            # Save individual CSV
            csv_path = RAW_DATA_DIR / f"{fund_name.lower().replace(' ', '_')}_nav.csv"
            df.to_csv(csv_path, index=False)
            logger.info(f"✅ Saved to {csv_path}")
            
            # Rate limiting
            time.sleep(1)
        
        logger.info(f"\n✅ Extract complete: {len(self.dataframes)} funds processed")
        return self.dataframes
    
    def transform(self):
        """Transform phase: Clean and validate data"""
        logger.info("\n" + "=" * 80)
        logger.info("🔄 TRANSFORM PHASE: Cleaning and validating data")
        logger.info("=" * 80)
        
        transformed_data = {}
        
        for scheme_code, data in self.dataframes.items():
            fund_name = data['fund_name']
            df = data['dataframe'].copy()
            
            logger.info(f"\n🔍 Validating {fund_name}")
            
            # Validation checks
            validations, issues = self.validate_nav_data(df)
            
            if issues:
                logger.warning(f"⚠️  Issues found:")
                for issue in issues:
                    logger.warning(f"   - {issue}")
            else:
                logger.info(f"✅ All validations passed")
            
            # Data transformations
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date').reset_index(drop=True)
            
            # Forward fill for missing trading days
            df = df.set_index('date').asfreq('D').reset_index()
            df[['scheme_code', 'fund_name']] = df[['scheme_code', 'fund_name']].fillna(method='ffill')
            df['nav'] = df['nav'].fillna(method='ffill')
            
            transformed_data[scheme_code] = {
                'fund_name': fund_name,
                'dataframe': df,
                'validations': validations
            }
            
            logger.info(f"✅ Transformed: {len(df)} records (after interpolation)")
        
        self.dataframes = transformed_data
        logger.info(f"\n✅ Transform complete")
        return self.dataframes
    
    def load(self):
        """Load phase: Load data into SQLite database"""
        logger.info("\n" + "=" * 80)
        logger.info("📤 LOAD PHASE: Loading data into SQLite")
        logger.info("=" * 80)
        
        cursor = self.connection.cursor()
        total_records = 0
        
        for scheme_code, data in self.dataframes.items():
            fund_name = data['fund_name']
            df = data['dataframe']
            
            logger.info(f"\n📊 Loading {fund_name}")
            
            try:
                # Convert date to string for SQLite
                df['date'] = df['date'].dt.strftime('%Y-%m-%d')
                
                # Insert or update records
                df.to_sql('nav_history', self.connection, if_exists='append', index=False)
                
                records_loaded = len(df)
                total_records += records_loaded
                
                logger.info(f"✅ Loaded {records_loaded} records")
                
            except sqlite3.IntegrityError as e:
                logger.warning(f"⚠️  Duplicate records skipped: {e}")
            except Exception as e:
                logger.error(f"❌ Load error for {fund_name}: {e}")
        
        self.connection.commit()
        logger.info(f"\n✅ Load complete: {total_records} total records inserted")
        
        # Verify load
        cursor.execute("SELECT COUNT(*) FROM nav_history")
        db_count = cursor.fetchone()[0]
        logger.info(f"✅ Database verification: {db_count} records in nav_history table")
        
        return total_records
    
    def run(self):
        """Run complete ETL pipeline"""
        try:
            logger.info("\n" + "=" * 80)
            logger.info("🚀 STARTING ETL PIPELINE")
            logger.info(f"   Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info("=" * 80)
            
            # Connect to database
            self.connect_db()
            self.create_schema()
            
            # Run ETL phases
            self.extract()
            self.transform()
            self.load()
            
            # Summary
            cursor = self.connection.cursor()
            cursor.execute("SELECT COUNT(DISTINCT scheme_code) FROM nav_history")
            funds_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM nav_history")
            records_count = cursor.fetchone()[0]
            
            logger.info("\n" + "=" * 80)
            logger.info("✅ ETL PIPELINE COMPLETED SUCCESSFULLY")
            logger.info("=" * 80)
            logger.info(f"📊 Summary:")
            logger.info(f"   - Funds loaded: {funds_count}")
            logger.info(f"   - Total NAV records: {records_count}")
            logger.info(f"   - Database: {self.db_path}")
            logger.info(f"   - Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info("=" * 80 + "\n")
            
        except Exception as e:
            logger.error(f"\n❌ PIPELINE FAILED: {e}")
            raise
        finally:
            self.close_db()


def main():
    """Main entry point"""
    try:
        pipeline = ETLPipeline()
        pipeline.run()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
