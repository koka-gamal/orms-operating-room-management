USE orms;
SELECT payment_status, currency, COUNT(*) AS payment_count,
       SUM(amount) AS gross_amount, SUM(completed_refund_amount) AS completed_refunds,
       SUM(remaining_amount) AS remaining_amount
FROM v_payment_summary
GROUP BY payment_status, currency
ORDER BY payment_status, currency;
