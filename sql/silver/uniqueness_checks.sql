/*
========================================================
SILVER LAYER — UNIQUENESS CHECKS
========================================================

Expected result: 0 duplicate records per table.
*/

-- 1. CUSTOMERS

SELECT
    'customers' AS table_name,
    count() - uniqExact(tuple(org_id, customer_id, processing_date))
        AS duplicate_records
FROM silver.customers;


-- 2. CATEGORIES

SELECT
    'categories' AS table_name,
    count() - uniqExact(tuple(org_id, category_id, processing_date))
        AS duplicate_records
FROM silver.categories;


-- 3. SUPPLIERS

SELECT
    'suppliers' AS table_name,
    count() - uniqExact(tuple(org_id, supplier_id, processing_date))
        AS duplicate_records
FROM silver.suppliers;


-- 4. PRODUCTS

SELECT
    'products' AS table_name,
    count() - uniqExact(tuple(org_id, product_id, processing_date))
        AS duplicate_records
FROM silver.products;


-- 5. DISCOUNTS

SELECT
    'discounts' AS table_name,
    count() - uniqExact(tuple(org_id, discount_id, processing_date))
        AS duplicate_records
FROM silver.discounts;


-- 6. ORDERS

SELECT
    'orders' AS table_name,
    count() - uniqExact(tuple(org_id, order_id, processing_date))
        AS duplicate_records
FROM silver.orders;


-- 7. ORDER ITEMS

SELECT
    'order_items' AS table_name,
    count() - uniqExact(tuple(org_id, order_item_id, processing_date))
        AS duplicate_records
FROM silver.order_items;


-- 8. PAYMENTS

SELECT
    'payments' AS table_name,
    count() - uniqExact(tuple(org_id, payment_id, processing_date))
        AS duplicate_records
FROM silver.payments;


-- 9. INVENTORY

SELECT
    'inventory' AS table_name,
    count() - uniqExact(tuple(org_id, inventory_id, processing_date))
        AS duplicate_records
FROM silver.inventory;


-- 10. SHIPMENTS

SELECT
    'shipments' AS table_name,
    count() - uniqExact(tuple(org_id, shipment_id, processing_date))
        AS duplicate_records
FROM silver.shipments;


-- 11. RETURNS

SELECT
    'returns' AS table_name,
    count() - uniqExact(tuple(org_id, return_id, processing_date))
        AS duplicate_records
FROM silver.returns;


-- 12. REVIEWS

SELECT
    'reviews' AS table_name,
    count() - uniqExact(tuple(org_id, review_id, processing_date))
        AS duplicate_records
FROM silver.reviews;

