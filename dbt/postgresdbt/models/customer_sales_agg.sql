SELECT
    c.customer_id,
    c.customer_name,
    SUM(s.total_amount) AS total_revenue,
    COUNT(s.id) AS order_count
FROM {{ ref('sales') }} s
JOIN {{ ref('customers') }} c
  ON s.customer_id = c.customer_id
GROUP BY
    c.customer_id,
    c.customer_name
ORDER BY
    total_revenue DESC 