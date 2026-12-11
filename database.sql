CREATE DATABASE IF NOT EXISTS greenswap CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE greenswap;

CREATE TABLE IF NOT EXISTS users (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 name VARCHAR(120) NOT NULL,
 email VARCHAR(255) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL,
 phone VARCHAR(30) DEFAULT '',
 role ENUM('user','admin') NOT NULL DEFAULT 'user',
 status ENUM('active','suspended') NOT NULL DEFAULT 'active',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS listings (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 owner_id BIGINT UNSIGNED NOT NULL,
 title VARCHAR(180) NOT NULL,
 category VARCHAR(80) NOT NULL,
 description TEXT NOT NULL,
 item_condition VARCHAR(40) NOT NULL,
 listing_type ENUM('Donation','Exchange','Sale') NOT NULL DEFAULT 'Donation',
 price DECIMAL(10,2) NOT NULL DEFAULT 0,
 image_path VARCHAR(500),
 status ENUM('available','reserved','completed','removed') NOT NULL DEFAULT 'available',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_listing_owner FOREIGN KEY(owner_id) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS food_listings (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 owner_id BIGINT UNSIGNED NOT NULL,
 title VARCHAR(180) NOT NULL,
 description TEXT,
 quantity VARCHAR(100) NOT NULL,
 pickup_location VARCHAR(255) NOT NULL,
 available_until DATE NOT NULL,
 status ENUM('available','reserved','completed','removed') NOT NULL DEFAULT 'available',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_food_owner FOREIGN KEY(owner_id) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS requests (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 listing_id BIGINT UNSIGNED NULL,
 food_listing_id BIGINT UNSIGNED NULL,
 requester_id BIGINT UNSIGNED NOT NULL,
 owner_id BIGINT UNSIGNED NOT NULL,
 message VARCHAR(1000) DEFAULT '',
 status ENUM('pending','accepted','declined','completed','cancelled') NOT NULL DEFAULT 'pending',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_requester FOREIGN KEY(requester_id) REFERENCES users(id),
 CONSTRAINT fk_request_owner FOREIGN KEY(owner_id) REFERENCES users(id),
 CONSTRAINT fk_request_listing FOREIGN KEY(listing_id) REFERENCES listings(id),
 CONSTRAINT fk_request_food FOREIGN KEY(food_listing_id) REFERENCES food_listings(id),
 CONSTRAINT chk_request_target CHECK ((listing_id IS NOT NULL AND food_listing_id IS NULL) OR
                                      (listing_id IS NULL AND food_listing_id IS NOT NULL)),
 UNIQUE KEY uq_product_request(listing_id,requester_id),
 UNIQUE KEY uq_food_request(food_listing_id,requester_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS notifications (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 user_id BIGINT UNSIGNED NOT NULL,
 title VARCHAR(150) NOT NULL,
 message VARCHAR(1000) NOT NULL,
 is_read BOOLEAN NOT NULL DEFAULT FALSE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_notification_user FOREIGN KEY(user_id) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS impact_events (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 user_id BIGINT UNSIGNED NOT NULL,
 event_type ENUM('shared','received') NOT NULL,
 item_type ENUM('product','food') NOT NULL,
 item_id BIGINT UNSIGNED NOT NULL,
 notes VARCHAR(500) DEFAULT '',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_impact_user FOREIGN KEY(user_id) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE INDEX idx_listing_status ON listings(status,created_at);
CREATE INDEX idx_food_status ON food_listings(status,available_until);
CREATE INDEX idx_requests_owner_status ON requests(status,created_at);
