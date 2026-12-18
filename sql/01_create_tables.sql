CREATE DATABASE IF NOT EXISTS sa_bank_reviews_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE sa_bank_reviews_db;

-- 1. Dimension table for anonymized banks
CREATE TABLE IF NOT EXISTS bank_metadata (
    bank_label VARCHAR(20) PRIMARY KEY,
    platform VARCHAR(30) NOT NULL DEFAULT 'Google Play',
    country_code CHAR(2) NOT NULL DEFAULT 'ZA',
    sampling_notes VARCHAR(255) NULL
) ENGINE=InnoDB;

-- 2. Fact table for cleaned reviews (loaded from sa_banks_reviews_cleaned.csv)
CREATE TABLE IF NOT EXISTS bank_reviews (
    review_id CHAR(16) PRIMARY KEY,
    bank_label VARCHAR(20) NOT NULL,
    review_date DATETIME NOT NULL,
    review_month DATE NOT NULL,
    score TINYINT UNSIGNED NOT NULL,
    star_sentiment VARCHAR(16) NOT NULL,
    thumbs_up INT UNSIGNED NOT NULL DEFAULT 0,
    clean_text MEDIUMTEXT NOT NULL,
    has_text BOOLEAN NOT NULL DEFAULT TRUE,
    char_count INT UNSIGNED NOT NULL DEFAULT 0,
    word_count INT UNSIGNED NOT NULL DEFAULT 0,
    CONSTRAINT chk_score_range CHECK (score BETWEEN 1 AND 5),
    CONSTRAINT fk_reviews_bank
        FOREIGN KEY (bank_label) REFERENCES bank_metadata(bank_label)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_reviews_bank_month (bank_label, review_month),
    INDEX idx_reviews_score (score),
    INDEX idx_reviews_sentiment (star_sentiment)
) ENGINE=InnoDB;

-- 3. NLP sentiment table linked 1:1 to bank_reviews
CREATE TABLE IF NOT EXISTS sentiment_analysis (
    review_id CHAR(16) PRIMARY KEY,
    vader_compound DECIMAL(6,4) NULL,
    vader_sentiment VARCHAR(16) NULL,
    transformer_sentiment VARCHAR(16) NULL,
    transformer_confidence DECIMAL(6,4) NULL,
    sentiment_mismatch BOOLEAN NOT NULL DEFAULT FALSE,
    scored_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sentiment_review
        FOREIGN KEY (review_id) REFERENCES bank_reviews(review_id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- 4. Friction classification table (supports 1:N tags per review)
CREATE TABLE IF NOT EXISTS friction_categories (
    friction_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    review_id CHAR(16) NOT NULL,
    friction_category VARCHAR(64) NOT NULL,
    matched_keywords VARCHAR(255) NULL,
    CONSTRAINT fk_friction_review
        FOREIGN KEY (review_id) REFERENCES bank_reviews(review_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    INDEX idx_friction_category (friction_category),
    INDEX idx_friction_review (review_id)
) ENGINE=InnoDB;