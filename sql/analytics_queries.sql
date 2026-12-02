-- 1. Monthly Revenue & Order Summary
CREATE VIEW IF NOT EXISTS v_monthly_revenue AS
SELECT 
    STRFTIME('%Y-%m', order_date) AS sales_month,
    COUNT(transaction_id) AS total_orders,
    SUM(quantity) AS total_items_sold,
    ROUND(SUM(net_amount), 2) AS total_net_revenue,
    ROUND(AVG(net_amount), 2) AS avg_order_value
FROM fact_sales
GROUP BY sales_month
ORDER BY sales_month ASC;

-- 2. Category Revenue Breakdown
CREATE VIEW IF NOT EXISTS v_category_performance AS
SELECT 
    p.category_name,
    COUNT(s.transaction_id) AS total_orders,
    ROUND(SUM(s.net_amount), 2) AS category_revenue,
    ROUND(AVG(s.review_score), 2) AS avg_satisfaction_score
FROM fact_sales s
JOIN dim_product p ON s.product_id = p.product_id
GROUP BY p.category_name
ORDER BY category_revenue DESC;