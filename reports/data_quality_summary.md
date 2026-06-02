# Data Quality Summary Report

**Generated:** [Auto-generated on data ingestion]

## Executive Summary

This report documents data quality issues identified during the initial data ingestion phase. All issues should be addressed before proceeding to analysis.

---

## Dataset Overview

| Dataset | Records | Columns | Size | Status |
|---------|---------|---------|------|--------|
| fund_master | TBD | TBD | TBD | 🔍 Pending |
| nav_history | TBD | TBD | TBD | 🔍 Pending |
| performance | TBD | TBD | TBD | 🔍 Pending |

---

## Data Quality Issues

### 1. Missing Values

#### Critical Issues
- [ ] Fund Master: Missing AMFI codes
- [ ] NAV History: Missing NAV values
- [ ] Performance: Missing return values

#### Observations
- Datasets with >10% missing values
- Columns with complete nullity
- Sparse data periods

**Action Items:**
- [ ] Identify root causes
- [ ] Decide handling strategy (imputation/removal)
- [ ] Document decisions in processing log

---

### 2. Duplicate Rows

#### Findings
- [ ] Fund Master duplicates
- [ ] NAV History duplicates
- [ ] Performance duplicates

**Status:** 🔍 To be analyzed

---

### 3. Data Type Issues

#### Type Mismatches
- [ ] Numeric fields stored as strings
- [ ] Date fields with inconsistent formats
- [ ] Boolean fields with wrong types

**Examples:**
```
- Scheme Code: Expected integer, found string
- NAV: Expected float, found string with commas
- Date: Format variations (DD-MM-YYYY vs YYYY-MM-DD)
```

---

### 4. Value Range Validation

#### AUM (Assets Under Management)
- [ ] Negative AUM values detected
- [ ] Suspiciously high/low values
- [ ] Outliers requiring investigation

**Range Check:**
```
Expected: 0 <= AUM <= 1,000,000 Crores
```

#### NAV (Net Asset Value)
- [ ] Missing NAV values
- [ ] NAV <= 0 detected
- [ ] Extreme fluctuations

**Range Check:**
```
Expected: NAV > 0
```

#### Risk Grades
- [ ] Invalid risk grade values
- [ ] Missing risk classifications
- [ ] Inconsistent grading schemes

**Valid Values:** Low, Medium, High, Very High

---

### 5. Code Validation

#### AMFI Scheme Codes
- [ ] Missing AMFI codes
- [ ] Invalid code formats
- [ ] Duplicate scheme codes

**Cross-Validation:**
```
Fund Master Codes: {master_count} codes
NAV History Codes: {nav_count} codes
Missing in NAV: {missing_count} codes
Extra in NAV: {extra_count} codes
```

---

### 6. Temporal Issues

#### Date Consistency
- [ ] Dates in future
- [ ] Dates before fund inception
- [ ] Date gaps in time series

#### Fund Inception Dates
- [ ] Missing inception dates
- [ ] Inception dates in future
- [ ] NAV data before inception

---

## Summary Statistics

### Issue Severity

| Severity | Count | Status |
|----------|-------|--------|
| 🔴 Critical | TBD | Blocks processing |
| 🟠 High | TBD | Must be addressed |
| 🟡 Medium | TBD | Should be resolved |
| 🟢 Low | TBD | Nice to address |

---

## Recommendations

### Priority 1: Critical Fixes
1. Remove/handle duplicate records
2. Validate AMFI codes across datasets
3. Fix negative AUM values
4. Standardize date formats

### Priority 2: Data Standardization
1. Convert all numeric fields to proper types
2. Validate risk grades
3. Fill critical missing values
4. Standardize column names

### Priority 3: Quality Improvements
1. Identify and handle outliers
2. Document data transformations
3. Create data lineage documentation
4. Set up automated quality checks

---

## Validation Rules

### Fund Master
```python
- scheme_code: Required, unique, integer
- fund_name: Required, string
- category: Required, one of [Equity, Debt, Hybrid, Liquid, Gold, Other]
- subcategory: Required, string
- risk_grade: Required, one of [Low, Medium, High, Very High]
- inception_date: Required, valid date, not in future
- aum: Numeric, >= 0
```

### NAV History
```python
- date: Required, valid date
- scheme_code: Required, integer, exists in fund_master
- nav: Required, numeric, > 0
- purchase_price: Optional, numeric, > 0
- redemption_price: Optional, numeric, > 0
```

---

## Next Steps

1. **Data Cleaning** (Day 1-2)
   - Handle missing values
   - Fix data types
   - Remove duplicates

2. **Validation** (Day 2-3)
   - Run automated checks
   - Manual inspection of outliers
   - Cross-reference validations

3. **Documentation** (Day 3-4)
   - Create data dictionary
   - Document transformations
   - Update quality metrics

4. **Archive** (Day 4)
   - Save processed datasets
   - Backup raw data
   - Version control commit

---

**Report Status:** 🔍 Under Review
**Last Updated:** [Generated automatically]
**Next Review:** After data cleaning phase
