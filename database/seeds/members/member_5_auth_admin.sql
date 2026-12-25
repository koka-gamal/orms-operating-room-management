USE orms;

INSERT INTO user_account (user_id, email, password_hash, role, status, full_name)
VALUES (9001, 'dr.demo@example.test', '$argon2id$v=19$m=65536,t=3,p=4$L3mG8gra4ZPfxAVuxhftAg$dnaHNFcs4L4xd8/UHtLVQbzCPPYiC3cowFuFy4IVpIE', 'doctor', 'active', 'Dr. Demo')
ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash), full_name = VALUES(full_name), role = VALUES(role), status = VALUES(status);
