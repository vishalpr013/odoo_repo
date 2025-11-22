-- Update existing users with 'user' role to 'STAFF' role for consistency
UPDATE users 
SET role = 'STAFF' 
WHERE role = 'user';

-- Verify the update
SELECT id, name, email, role FROM users ORDER BY role, email;
