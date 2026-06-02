# BlueStock MF Capstone Project

A comprehensive mutual fund analysis project tracking NAV performance, risk profiles, and portfolio management insights.

## Project Structure

```
bluestock_mf_capstone/
├── data/
│   ├── raw/          # Original CSV files
│   ├── processed/    # Cleaned data
│   └── db/          # Database files
├── notebooks/        # Jupyter analysis notebooks
├── scripts/          # Python scripts for data processing
├── sql/             # SQL queries and schemas
├── dashboard/       # Dashboard components
├── reports/         # Generated reports and summaries
└── README.md        # This file
```

## Setup Instructions

### 1. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Data Ingestion
```bash
python scripts/data_ingestion.py
python scripts/live_nav_fetch.py
```

## Day 1 Deliverables
- ✓ Folder structure created
- ✓ Git repository initialized
- ✓ Virtual environment setup
- ✓ Required packages installed
- Data ingestion scripts
- Data quality assessment
- Live NAV data fetched
