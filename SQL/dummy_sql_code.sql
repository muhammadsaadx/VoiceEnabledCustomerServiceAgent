-- 1. Drop existing database
DROP DATABASE IF EXISTS VoiceEnabledCustomerServiceAgent;

-- 2. Create new database
CREATE DATABASE VoiceEnabledCustomerServiceAgent;
USE VoiceEnabledCustomerServiceAgent;

-- 3. Create Orders table with return_eligible column
CREATE TABLE Orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL,
    tracking_number VARCHAR(100) NOT NULL,
    return_eligible BOOLEAN DEFAULT TRUE
);

-- 4. Create Returns table
CREATE TABLE Returns (
    return_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    customer_id INT NOT NULL,
    reason VARCHAR(255) NOT NULL,
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id)
);

-- 5. Insert dummy data into Orders with return_eligible set to TRUE
INSERT INTO Orders (order_id, customer_id, order_date, status, tracking_number, return_eligible)
VALUES
(123, 101, '2025-08-20', 'Shipped', 'TRK123456789', TRUE),
(345, 102, '2025-08-18', 'Delivered', 'TRK987654321', TRUE),
(567, 103, '2025-08-15', 'In Transit', 'TRK555666777', TRUE),
(789, 104, '2025-08-10', 'Cancelled', 'TRK111222333', TRUE),
(901, 105, '2025-08-22', 'Processing', 'TRK444555666', TRUE),
(111, 201, '2025-08-25', 'Delivered', 'TRK222333444', TRUE),
(222, 202, '2025-08-24', 'Delivered', 'TRK555666888', TRUE),
(333, 203, '2025-6-23', 'Delivered', 'TRK999888777', TRUE);

-- 6. Insert dummy data into Returns with matching order IDs
INSERT INTO Returns (order_id, customer_id, reason, status)
VALUES
(345, 102, 'Item damaged on arrival', 'Approved'),
(567, 103, 'Wrong size received', 'Pending'),
(901, 105, 'Changed mind about product', 'Rejected');

-- 7. Display Orders table
SELECT * FROM Orders;

-- 8. Display Returns table
SELECT * FROM Returns;