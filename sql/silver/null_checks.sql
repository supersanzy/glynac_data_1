-- 1. CUSTOMERS

SELECT
    'customers' AS table_name,
    countIf(isNull(customer_id)) AS missing_customer_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(first_name)) AS missing_first_name,
    countIf(isNull(last_name)) AS missing_last_name,
    countIf(isNull(email)) AS missing_email,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.customers;


-- 2. CATEGORIES

SELECT
    'categories' AS table_name,
    countIf(isNull(category_id)) AS missing_category_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(category_name)) AS missing_category_name,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.categories;


-- 3. SUPPLIERS

SELECT
    'suppliers' AS table_name,
    countIf(isNull(supplier_id)) AS missing_supplier_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(supplier_name)) AS missing_supplier_name,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.suppliers;


-- 4. PRODUCTS

SELECT
    'products' AS table_name,
    countIf(isNull(product_id)) AS missing_product_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(category_id)) AS missing_category_id,
    countIf(isNull(supplier_id)) AS missing_supplier_id,
    countIf(isNull(product_name)) AS missing_product_name,
    countIf(isNull(sku)) AS missing_sku,
    countIf(isNull(unit_price)) AS missing_unit_price,
    countIf(isNull(is_active)) AS missing_is_active,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.products;


-- 5. DISCOUNTS

SELECT
    'discounts' AS table_name,
    countIf(isNull(discount_id)) AS missing_discount_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(discount_name)) AS missing_discount_name,
    countIf(isNull(discount_type)) AS missing_discount_type,
    countIf(isNull(discount_percentage)) AS missing_discount_percentage,
    countIf(isNull(valid_from)) AS missing_valid_from,
    countIf(isNull(valid_until)) AS missing_valid_until,
    countIf(isNull(is_active)) AS missing_is_active,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.discounts;


-- 6. ORDERS

SELECT
    'orders' AS table_name,
    countIf(isNull(order_id)) AS missing_order_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(customer_id)) AS missing_customer_id,
    countIf(isNull(order_date)) AS missing_order_date,
    countIf(isNull(order_status)) AS missing_order_status,
    countIf(isNull(total_amount)) AS missing_total_amount,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.orders;


-- 7. ORDER ITEMS

SELECT
    'order_items' AS table_name,
    countIf(isNull(order_item_id)) AS missing_order_item_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(order_id)) AS missing_order_id,
    countIf(isNull(product_id)) AS missing_product_id,
    countIf(isNull(quantity)) AS missing_quantity,
    countIf(isNull(unit_price)) AS missing_unit_price,
    countIf(isNull(subtotal)) AS missing_subtotal,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.order_items;


-- 8. PAYMENTS

SELECT
    'payments' AS table_name,
    countIf(isNull(payment_id)) AS missing_payment_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(order_id)) AS missing_order_id,
    countIf(isNull(payment_method)) AS missing_payment_method,
    countIf(isNull(payment_status)) AS missing_payment_status,
    countIf(isNull(amount)) AS missing_amount,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.payments;


-- 9. INVENTORY

SELECT
    'inventory' AS table_name,
    countIf(isNull(inventory_id)) AS missing_inventory_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(product_id)) AS missing_product_id,
    countIf(isNull(quantity_available)) AS missing_quantity_available,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.inventory;


-- 10. SHIPMENTS

SELECT
    'shipments' AS table_name,
    countIf(isNull(shipment_id)) AS missing_shipment_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(order_id)) AS missing_order_id,
    countIf(isNull(shipping_provider)) AS missing_shipping_provider,
    countIf(isNull(shipment_status)) AS missing_shipment_status,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.shipments;


-- 11. RETURNS

SELECT
    'returns' AS table_name,
    countIf(isNull(return_id)) AS missing_return_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(order_id)) AS missing_order_id,
    countIf(isNull(return_reason)) AS missing_return_reason,
    countIf(isNull(return_status)) AS missing_return_status,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.returns;


-- 12. REVIEWS

SELECT
    'reviews' AS table_name,
    countIf(isNull(review_id)) AS missing_review_id,
    countIf(isNull(org_id)) AS missing_org_id,
    countIf(isNull(customer_id)) AS missing_customer_id,
    countIf(isNull(order_item_id)) AS missing_order_item_id,
    countIf(isNull(rating)) AS missing_rating,
    countIf(isNull(processing_date)) AS missing_processing_date
FROM silver.reviews;
