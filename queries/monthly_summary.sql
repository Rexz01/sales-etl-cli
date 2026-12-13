SELECT
    c.region,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(o.amount - o.discount), 2) AS net_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.status = 'COMPLETED'
  AND (
case
	when instr(o.order_date ,'/')>0 then
	SUBSTR(o.order_date,7,4 )||'-'||SUBSTR(o.order_date ,4,2)||'-'||SUBSTR(o.order_date ,1,2)
	else o.order_date 
	end)
  between :start_date and :end_date
  

