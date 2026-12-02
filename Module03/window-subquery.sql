-- Late orders per customer: baseline
SELECT c.customer_id, c.name, COUNT(*) AS late_orders
FROM orders o
JOIN customer c ON c.customer_id = o.customer_id
WHERE o.status = 'late'
GROUP BY c.customer_id, c.name
ORDER BY late_orders DESC;

-- Correlated-subquery rewrite
SELECT c.customer_id,
       c.name,
       (SELECT COUNT(*)
        FROM orders o
        WHERE o.customer_id = c.customer_id
          AND o.status = 'late') AS late_orders
FROM customer c
ORDER BY late_orders DESC;

-- Window-function rewrite
WITH late_rows AS (
    SELECT c.customer_id, c.name
    FROM orders o
    JOIN customer c ON c.customer_id = o.customer_id
    WHERE o.status = 'late'
)
SELECT DISTINCT customer_id,
       name,
       COUNT(*) OVER (PARTITION BY customer_id, name) AS late_orders
FROM late_rows
ORDER BY late_orders DESC;
