import os
import pandas as pd
from sqlalchemy import create_engine

# File Paths
RAW_DATA_PATH = "data/raw_transactions.csv"
DB_PATH = "data/enterprise_warehouse.db"

def run_etl():
    print("Starting Enterprise Data Pipeline...")
    
    if not os.path.exists(RAW_DATA_PATH):
        raise FileNotFoundError(f"Could not find {RAW_DATA_PATH}. Make sure your CSV is in the data/ directory.")

    # 1. Ingest Raw CSV Data
    df = pd.read_csv(RAW_DATA_PATH)
    print(f"Loaded {len(df)} raw transaction records.")

    # 2. Data Cleaning & Handling Missing Values
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['review_score'] = df['review_score'].fillna(-1)  # -1 represents unrated orders
    df['gender'] = df['gender'].fillna('Unknown')
    df['age'] = df['age'].astype(int)
    
    # Clean textual fields
    df['category_name'] = df['category_name'].str.strip()
    df['product_name'] = df['product_name'].str.strip()
    df['city'] = df['city'].str.strip()

    # 3. Feature Engineering (Gross, Discount & Net Amount)
    df['gross_amount'] = df['quantity'] * df['price']
    
    # 5% volume discount applied to bulk orders (> 3 items)
    df['discount_amount'] = df.apply(
        lambda r: round(r['gross_amount'] * 0.05, 2) if r['quantity'] > 3 else 0.0, 
        axis=1
    )
    df['net_amount'] = df['gross_amount'] - df['discount_amount']

    # 4. Resolve Duplicate product_id Issues (Create Unique Primary Keys)
    # Generate a unique composite key for products (product_id + product_name)
    df['product_key'] = df['product_id'].astype(str) + "_" + df['product_name'].str.replace(" ", "_")

    # 5. Build Star Schema Dimension & Fact Tables
    
    # Dimension 1: Customer
    dim_customer = df[['customer_id', 'gender', 'age', 'city']].drop_duplicates(
        subset=['customer_id']
    ).reset_index(drop=True)
    
    # Dimension 2: Product (Unique Primary Key: product_key)
    dim_product = df[[
        'product_key', 'product_id', 'product_name', 'category_id', 'category_name', 'price'
    ]].drop_duplicates(subset=['product_key']).reset_index(drop=True)

    # Fact Table: Sales Transactions
    fact_sales = df[[
        'customer_id', 'product_key', 'order_date', 'quantity', 
        'price', 'discount_amount', 'gross_amount', 'net_amount', 
        'payment_method', 'review_score'
    ]].reset_index(drop=True)
    
    # Assign surrogate primary key for fact table
    fact_sales.index.name = 'transaction_id'
    fact_sales = fact_sales.reset_index()

    # 6. Load into Relational Data Warehouse (SQLite)
    engine = create_engine(f"sqlite:///{DB_PATH}")
    dim_customer.to_sql('dim_customer', engine, if_exists='replace', index=False)
    dim_product.to_sql('dim_product', engine, if_exists='replace', index=False)
    fact_sales.to_sql('fact_sales', engine, if_exists='replace', index=False)
    print(f"Database updated at: {DB_PATH}")

    # 7. Export Clean CSV Files for Power BI (Avoids ODBC lock issues)
    dim_customer.to_csv('data/dim_customer.csv', index=False)
    dim_product.to_csv('data/dim_product.csv', index=False)
    fact_sales.to_csv('data/fact_sales.csv', index=False)
    print("Clean CSV files exported to data/ directory.")

    print("\n ETL Pipeline Completed Successfully!")
    print(f"   • Customers: {len(dim_customer)} unique records")
    print(f"   • Products:  {len(dim_product)} unique records")
    print(f"   • Sales:     {len(fact_sales)} transaction rows")

if __name__ == "__main__":
    run_etl()