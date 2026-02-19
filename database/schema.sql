-- Inventory Management System - Database Schema
-- This script creates the database tables for the system
-- Run this after creating the database: mysql> SOURCE database/schema.sql

-- =====================================================
-- USERS TABLE
-- =====================================================
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'USER' COMMENT 'ADMIN or USER',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='System users with authentication';

-- =====================================================
-- PRODUCTS TABLE
-- =====================================================
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) UNIQUE NOT NULL,
    description LONGTEXT,
    quantity INT DEFAULT 0 NOT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_products_created_by FOREIGN KEY (created_by) REFERENCES users(id),
    INDEX idx_name (name),
    INDEX idx_quantity (quantity),
    INDEX idx_created_by (created_by)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Inventory products/items';

-- =====================================================
-- STOCK_LOGS TABLE
-- =====================================================
CREATE TABLE IF NOT EXISTS stock_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    change INT NOT NULL COMMENT 'Positive for increase, negative for decrease',
    reason VARCHAR(255),
    updated_by INT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_stock_logs_product_id FOREIGN KEY (product_id) REFERENCES products(id),
    CONSTRAINT fk_stock_logs_updated_by FOREIGN KEY (updated_by) REFERENCES users(id),
    INDEX idx_product_id (product_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_updated_by (updated_by)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Audit trail for all stock changes';

-- =====================================================
-- INDEXES FOR BETTER PERFORMANCE
-- =====================================================
-- Additional composite indexes for common queries
ALTER TABLE products ADD INDEX idx_created_by_created_at (created_by, created_at);
ALTER TABLE stock_logs ADD INDEX idx_product_timestamp (product_id, timestamp);
ALTER TABLE users ADD INDEX idx_created_at (created_at);

-- =====================================================
-- VIEWS (Optional - for reporting)
-- =====================================================
-- Overall stock summary
CREATE OR REPLACE VIEW vw_product_summary AS
SELECT 
    p.id,
    p.name,
    p.description,
    p.quantity,
    u.username AS created_by_username,
    p.created_at
FROM products p
LEFT JOIN users u ON p.created_by = u.id;

-- Stock change history with user info
CREATE OR REPLACE VIEW vw_stock_history AS
SELECT 
    sl.id,
    sl.product_id,
    p.name AS product_name,
    sl.change,
    sl.reason,
    u.username AS updated_by_username,
    sl.timestamp
FROM stock_logs sl
JOIN products p ON sl.product_id = p.id
JOIN users u ON sl.updated_by = u.id
ORDER BY sl.timestamp DESC;
