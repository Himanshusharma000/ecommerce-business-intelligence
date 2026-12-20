-- Run with: sqlite3 data/processed/retail.db < sql/analysis.sql
-- 1. Monthly revenue and average order value
SELECT substr(InvoiceDate,1,7) AS month, SUM(line_value) AS revenue_gbp,
       COUNT(DISTINCT InvoiceNo) AS orders,
       SUM(line_value)/COUNT(DISTINCT InvoiceNo) AS avg_order_value
FROM sales GROUP BY month ORDER BY month;

-- 2. Country contribution
SELECT Country, SUM(line_value) AS revenue_gbp, COUNT(DISTINCT InvoiceNo) AS orders
FROM sales GROUP BY Country ORDER BY revenue_gbp DESC;

-- 3. Top 20 products
SELECT StockCode, MAX(Description) AS product, SUM(Quantity) AS units,
       SUM(line_value) AS revenue_gbp
FROM sales GROUP BY StockCode ORDER BY revenue_gbp DESC LIMIT 20;

-- 4. Customer RFM summary
SELECT CustomerID, MAX(InvoiceDate) AS last_purchase,
       COUNT(DISTINCT InvoiceNo) AS frequency, SUM(line_value) AS monetary
FROM sales WHERE CustomerID IS NOT NULL GROUP BY CustomerID
ORDER BY monetary DESC LIMIT 100;

-- 5. Cancellation value (reported separately; do not subtract blindly without validating business rules)
SELECT COUNT(DISTINCT InvoiceNo) AS cancellation_invoices,
       SUM(ABS(line_value)) AS cancellation_line_value
FROM cancellations;
