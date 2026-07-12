-- =====================================================================
-- SmartNivesh Database Schema (reference only)
-- You do NOT need to run this manually - Hibernate creates these tables
-- automatically on startup because of `spring.jpa.hibernate.ddl-auto=update`
-- in application.properties. This file is here so you can explain the
-- schema in an interview / include it in documentation.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS smartnivesh;
USE smartnivesh;

CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,       -- BCrypt hash, never plain text
    full_name VARCHAR(255),
    age INT,
    risk_profile VARCHAR(20),             -- LOW / MEDIUM / HIGH
    created_at DATE
);

CREATE TABLE incomes (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    source VARCHAR(255),
    amount DOUBLE,
    received_date DATE,
    recurring_monthly BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE expenses (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    category VARCHAR(100),
    amount DOUBLE,
    spent_date DATE,
    note VARCHAR(500),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE investments (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    type VARCHAR(30),                      -- MUTUAL_FUND / STOCK / ETF / SIP / FNO / GOLD / FIXED_DEPOSIT
    name VARCHAR(255),
    invested_amount DOUBLE,
    current_value DOUBLE,
    start_date DATE,
    is_sip BOOLEAN DEFAULT FALSE,
    sip_monthly_amount DOUBLE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE savings_goals (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    goal_name VARCHAR(255),
    target_amount DOUBLE,
    current_amount DOUBLE DEFAULT 0,
    target_date DATE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- =====================================================================
-- ENTITY RELATIONSHIP DIAGRAM (text form)
-- =====================================================================
--
--   users (1) ----< (many) incomes
--   users (1) ----< (many) expenses
--   users (1) ----< (many) investments
--   users (1) ----< (many) savings_goals
--
-- Every table other than `users` has a user_id foreign key.
-- One user can have MANY incomes, expenses, investments, and goals -
-- this is a classic "one-to-many" relationship, modelled in JPA using
-- @ManyToOne on the child entity pointing back to User.
-- =====================================================================
