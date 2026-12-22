/*
========================================================
SILVER LAYER — RELATIONAL INTEGRITY CHECKS
========================================================

Purpose:
Validate parent-child relationships in the Silver layer.

Validation rule:
Every child record must reference an existing parent
record belonging to the same organisation.

Expected result for every check: 0 invalid records.

========================================================
*/


-- 1. ORDERS → CUSTOMERS

SELECT
    'orders_to_customers' AS check_name,
    count() AS invalid_records
FROM silver.orders AS o
LEFT JOIN silver.customers AS c
    ON o.org_id = c.org_id
    AND o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;


-- 2. ORDER ITEMS → ORDERS

SELECT
    'order_items_to_orders' AS check_name,
    count() AS invalid_records
FROM silver.order_items AS oi
LEFT JOIN silver.orders AS o
    ON oi.org_id = o.org_id
    AND oi.order_id = o.order_id
WHERE o.order_id IS NULL;


-- 3. ORDER ITEMS → PRODUCTS

SELECT
    'order_items_to_products' AS check_name,
    count() AS invalid_records
FROM silver.order_items AS oi
LEFT JOIN silver.products AS p
    ON oi.org_id = p.org_id
    AND oi.product_id = p.product_id
WHERE p.product_id IS NULL;


-- 4. PRODUCTS → CATEGORIES

SELECT
    'products_to_categories' AS check_name,
    count() AS invalid_records
FROM silver.products AS p
LEFT JOIN silver.categories AS c
    ON p.org_id = c.org_id
    AND p.category_id = c.category_id
WHERE c.category_id IS NULL;


-- 5. PRODUCTS → SUPPLIERS

SELECT
    'products_to_suppliers' AS check_name,
    count() AS invalid_records
FROM silver.products AS p
LEFT JOIN silver.suppliers AS s
    ON p.org_id = s.org_id
    AND p.supplier_id = s.supplier_id
WHERE s.supplier_id IS NULL;


-- 6. PAYMENTS → ORDERS

SELECT
    'payments_to_orders' AS check_name,
    count() AS invalid_records
FROM silver.payments AS p
LEFT JOIN silver.orders AS o
    ON p.org_id = o.org_id
    AND p.order_id = o.order_id
WHERE o.order_id IS NULL;


-- 7. SHIPMENTS → ORDERS

SELECT
    'shipments_to_orders' AS check_name,
    count() AS invalid_records
FROM silver.shipments AS s
LEFT JOIN silver.orders AS o
    ON s.org_id = o.org_id
    AND s.order_id = o.order_id
WHERE o.order_id IS NULL;


-- 8. RETURNS → ORDERS

SELECT
    'returns_to_orders' AS check_name,
    count() AS invalid_records
FROM silver.returns AS r
LEFT JOIN silver.orders AS o
    ON r.org_id = o.org_id
    AND r.order_id = o.order_id
WHERE o.order_id IS NULL;


-- 9. REVIEWS → CUSTOMERS

SELECT
    'reviews_to_customers' AS check_name,
    count() AS invalid_records
FROM silver.reviews AS r
LEFT JOIN silver.customers AS c
    ON r.org_id = c.org_id
    AND r.customer_id = c.customer_id
WHERE c.customer_id IS NULL;


-- 10. REVIEWS → ORDER ITEMS

SELECT
    'reviews_to_order_items' AS check_name,
    count() AS invalid_records
FROM silver.reviews AS r
LEFT JOIN silver.order_items AS oi
    ON r.org_id = oi.org_id
    AND r.order_item_id = oi.order_item_id
WHERE oi.order_item_id IS NULL;


-- 11. INVENTORY → PRODUCTS

SELECT
    'inventory_to_products' AS check_name,
    count() AS invalid_records
FROM silver.inventory AS i
LEFT JOIN silver.products AS p
    ON i.org_id = p.org_id
    AND i.product_id = p.product_id
WHERE p.product_id IS NULL;

