-- Initialize database for DoMaturkii platform
CREATE DATABASE IF NOT EXISTS domaturkii CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE domaturkii;

-- Grant privileges
GRANT ALL PRIVILEGES ON domaturkii.* TO 'app_user'@'%';
FLUSH PRIVILEGES;