USE orms;
CREATE OR REPLACE VIEW v_payment_summary AS
SELECT p.payment_id, p.appointment_id, p.operation_id, p.amount, p.currency,
       p.payment_date, p.status AS payment_status,
       COALESCE(r.refunded_amount, 0.00) AS completed_refund_amount,
       p.amount - COALESCE(r.refunded_amount, 0.00) AS remaining_amount
FROM payment AS p
LEFT JOIN (
  SELECT payment_id, SUM(amount) AS refunded_amount
  FROM refund WHERE status = 'completed' GROUP BY payment_id
) AS r ON r.payment_id = p.payment_id;

SELECT payment_status, currency, COUNT(*) AS payment_count,
       SUM(amount) AS gross_amount, SUM(completed_refund_amount) AS refunds,
       SUM(remaining_amount) AS remaining_amount
FROM v_payment_summary
GROUP BY payment_status, currency
ORDER BY payment_status, currency;
