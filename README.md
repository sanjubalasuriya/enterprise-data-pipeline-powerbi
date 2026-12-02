# Enterprise Data Pipeline & Interactive Power BI Analytics Dashboard

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SQL](https://img.shields.io/badge/SQL-SQLite-orange)
![Power BI](https://img.shields.io/badge/Power_BI-DAX-yellow)

## Project Overview

Modern enterprises handle transactional data fragmented across raw exports, making it difficult for business leaders to track revenue growth, evaluate product performance, or inspect customer dynamics in real-time.

This project delivers an automated **End-to-End Data Pipeline** and **Interactive Business Intelligence Dashboard** that ingests unorganized online retail logs, cleanses and normalizes missing values, constructs a Star Schema data warehouse, and surfaces executive KPIs.

---

## System Architecture & Workflow

```text
  [ Raw CSV Data ] ──► (1,000 Synthetic Transactions)
          │
          ▼
┌──────────────────────────┐
│  Python ETL (pandas)     │ ──► Data Cleaning & Missing Value Handling
│  • Handle Nulls / Types  │ ──► Unique Surrogate Keys (product_key)
│  • Feature Engineering   │ ──► Star Schema Normalization
└─────────┬────────────────┘
          │
          ├───────────────────────────────┐
          ▼                               ▼
┌──────────────────────────┐    ┌──────────────────────────┐
│ SQLite Data Warehouse    │    │ Clean Star Schema CSVs   │
│ • dim_customer           │    │ • dim_customer.csv       │
│ • dim_product            │    │ • dim_product.csv        │
│ • fact_sales             │    │ • fact_sales.csv         │
└─────────┬────────────────┘    └─────────┬────────────────┘
          │                               │
          ▼                               ▼
┌──────────────────────────┐    ┌──────────────────────────┐
│ Analytical SQL Views     │    │ Power BI Dashboard       │
│ • Monthly Trends         │    │ • DAX Measures (AOV, LTV)│
│ • Category Insights      │    │ • Interactive Slicers    │
└──────────────────────────┘    └──────────────────────────┘
```

---

## Data Warehouse Schema (Star Schema)

- **`fact_sales`**: Contains order metrics (`quantity`, `price`, `discount_amount`, `gross_amount`, `net_amount`, `review_score`, `payment_method`, `order_date`).
- **`dim_customer`**: Stores unique customer details (`customer_id`, `gender`, `age`, `city`).
- **`dim_product`**: Resolves composite product keys to ensure strict 1-to-Many primary key uniqueness (`product_key`, `product_id`, `product_name`, `category_id`, `category_name`, `price`).

---

## Business Intelligence & DAX Measures

The dashboard includes custom DAX measures for executive reporting:

- **Total Net Revenue:** `SUM(fact_sales[net_amount])`
- **Total Orders:** `COUNT(fact_sales[transaction_id])`
- **Average Order Value (AOV):** `DIVIDE([Total Net Revenue], [Total Orders], 0)`
- **Avg Customer Satisfaction:** `AVERAGE(fact_sales[review_score])`

---

## Repository Structure

```text
enterprise-data-pipeline-powerbi/
├── data/
│   ├── raw_transactions.csv
│   ├── enterprise_warehouse.db
│   ├── dim_customer.csv
│   ├── dim_product.csv
│   └── fact_sales.csv
├── src/
│   ├── __init__.py
│   └── etl_pipeline.py
├── sql/
│   └── analytics_queries.sql
├── dashboards/
│   ├── Executive_Sales_Dashboard.pbix
│   └── screenshots/
│       └── dashboard_overview.png
├── requirements.txt
├── .gitignore
└── README.md
```

---

## How to Run Locally

### 1. Clone & Set Up Virtual Environment

```bash
git clone [https://github.com/sanjubalasuriya/enterprise-data-pipeline-powerbi.git](https://github.com/sanjubalasuriya/enterprise-data-pipeline-powerbi.git)
cd enterprise-data-pipeline-powerbi
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Execute ETL Pipeline

Run the pipeline to process raw transactions, create database tables, and update clean CSVs:

```bash
python src/etl_pipeline.py
```

### 3. Run Analytical SQL Queries

Open `data/enterprise_warehouse.db` in any SQL viewer (such as VS Code SQLite extension) and execute queries located in `sql/analytics_queries.sql`.

### 4. Explore Power BI Dashboard

Open `dashboards/Executive_Sales_Dashboard.pbix` in Power BI Desktop to interact with the DAX measures and visuals.
