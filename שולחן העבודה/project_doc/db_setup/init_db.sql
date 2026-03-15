-- mysql initialization script
-- creates the test_db_sql database with table_1 and table_2
-- table_2 has a foreign key referencing table_1
-- run this once before starting any service: mysql -u root -p < db_setup/init_db.sql

CREATE DATABASE IF NOT EXISTS test_db_sql;
USE test_db_sql;

-- main records table
-- id is auto-increment primary key
-- record_id is a business-level unique identifier
CREATE TABLE IF NOT EXISTS table_1 (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    record_id   VARCHAR(64)  UNIQUE NOT NULL,
    name        VARCHAR(255) NOT NULL,
    email       VARCHAR(255),
    status      VARCHAR(50)  DEFAULT 'active',
    score       FLOAT        DEFAULT 0.0,
    is_active   BOOLEAN      DEFAULT TRUE,
    created_at  VARCHAR(50),
    updated_at  VARCHAR(50)
);

-- related records table
-- table_1_id is a foreign key pointing to table_1.id
-- provides a one-to-many relationship: one table_1 row can have many table_2 rows
CREATE TABLE IF NOT EXISTS table_2 (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    record_id    VARCHAR(64)  UNIQUE NOT NULL,
    table_1_id   INT          NOT NULL,
    description  TEXT,
    value        FLOAT        DEFAULT 0.0,
    category     VARCHAR(100) DEFAULT 'general',
    processed_at VARCHAR(50),
    FOREIGN KEY (table_1_id) REFERENCES table_1(id) ON DELETE CASCADE
);
