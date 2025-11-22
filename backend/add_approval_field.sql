-- Add is_approved field to users table
-- This allows admins to approve/disapprove user access

-- Add the column (defaults to TRUE for existing users so they don't get locked out)
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS is_approved BOOLEAN DEFAULT TRUE;

-- Update existing users to be approved
UPDATE users SET is_approved = TRUE WHERE is_approved IS NULL;

-- Make the column NOT NULL after setting defaults
ALTER TABLE users 
ALTER COLUMN is_approved SET NOT NULL;

-- Add an index for faster queries
CREATE INDEX IF NOT EXISTS idx_users_is_approved ON users(is_approved);

-- Show current users and their approval status
SELECT id, name, email, role, is_approved, created_at 
FROM users 
ORDER BY created_at DESC;
