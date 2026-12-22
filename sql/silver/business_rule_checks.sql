-- 1. VALID ORDER STATUSES

SELECT
    'orders' AS table_name,
    countIf(
        order_status NOT IN (
            'PENDING',
            'CONFIRMED',
            'CANCELLED',
            'PROCESSING',
            'SHIPPED',
            'DELIVERED'
        )
    ) AS invalid_records
FROM silver.orders;


-- 2. VALID PAYMENT STATUSES

SELECT
    'payments' AS table_name,
    countIf(
        payment_status NOT IN (
            'pending',
            'successful',
            'failed'
        )
    ) AS invalid_records
FROM silver.payments;


-- 3. VALID SHIPMENT STATUSES

SELECT
    'shipments' AS table_name,
    countIf(
        shipment_status NOT IN (
            'processing',
            'in_transit',
            'delivered'
        )
    ) AS invalid_records
FROM silver.shipments;


-- 4. FAILED PAYMENTS MUST NOT HAVE CONFIRMED OR SHIPPED ORDERS

SELECT
    'failed_payment_order_consistency' AS check_name,
    count() AS invalid_records
FROM silver.payments AS p
INNER JOIN silver.orders AS o
    ON p.org_id = o.org_id
    AND p.order_id = o.order_id
    AND p.processing_date = o.processing_date
WHERE p.payment_status = 'failed'
  AND o.order_status IN (
      'confirmed',
      'processing',
      'shipped',
      'delivered'
  );


-- 6. VALID REVIEW RATINGS

SELECT
    'reviews' AS table_name,
    countIf(rating < 1 OR rating > 5) AS invalid_records
FROM silver.reviews;


-- 7. NON-NEGATIVE ORDER AMOUNTS

SELECT
    'orders' AS table_name,
    countIf(total_amount < 0) AS invalid_records
FROM silver.orders;

-- 8. NON-NEGATIVE PAYMENT AMOUNTS

SELECT
    'payments' AS table_name,
    countIf(amount < 0) AS invalid_records
FROM silver.payments;

-- 9. NON-NEGATIVE ORDER ITEM AMOUNTS

SELECT
    'order_items' AS table_name,
    countIf(unit_price < 0 OR subtotal < 0) AS invalid_records
FROM silver.order_items;


-- 10. ORDER ITEM SUBTOTAL CONSISTENCY

SELECT
    'order_items' AS table_name,
    countIf(
        abs(subtotal - (quantity * unit_price)) > 0.01
    ) AS invalid_records
FROM silver.order_items;


-- 11. ORDER TOTAL RECONCILIATION

SELECT
    'orders' AS table_name,
    countIf(
        abs(o.total_amount - items.calculated_total) > 0.01
    ) AS invalid_records
FROM silver.orders AS o
INNER JOIN
(
    SELECT
        org_id,
        order_id,
        processing_date,
        sum(subtotal) AS calculated_total
    FROM silver.order_items
    GROUP BY
        org_id,
        order_id,
        processing_date
) AS items
    ON o.org_id = items.org_id
    AND o.order_id = items.order_id
    AND o.processing_date = items.processing_date;


-- 12. ORDERS WITHOUT ORDER ITEMS

SELECT
    'orders' AS table_name,
    countIf(items.order_id IS NULL) AS orders_without_items
FROM silver.orders AS o
LEFT JOIN
(
    SELECT DISTINCT
        org_id,
        order_id,
        processing_date
    FROM silver.order_items
) AS items
    ON o.org_id = items.org_id
    AND o.order_id = items.order_id
    AND o.processing_date = items.processing_date;