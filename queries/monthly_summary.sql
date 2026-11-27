SELECT
    c.region,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(o.amount - o.discount), 2) AS net_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.status = 'COMPLETED'
  AND o.order_date BETWEEN :start_date AND :end_date
GROUP BY c.region
ORDER BY net_revenue DESC;
