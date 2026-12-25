USE orms;
CREATE OR REPLACE VIEW v_active_doctors AS
SELECT d.doctor_id, d.name, d.specialty, d.degree, d.department_id,
       d.status AS doctor_status, ua.user_id, ua.email, ua.status AS account_status
FROM doctor AS d
JOIN user_account AS ua ON ua.user_id = d.user_id
WHERE d.status = 'active' AND ua.status = 'active';

SELECT role, status, COUNT(*) AS account_count
FROM user_account
GROUP BY role, status
ORDER BY role, status;
