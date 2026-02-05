-- 商机监控助手 - MySQL DDL

CREATE DATABASE IF NOT EXISTS `bomon`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE `bomon`;

-- 1. 目标企业表
CREATE TABLE IF NOT EXISTS `companies` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(255) NOT NULL,
  `industry` VARCHAR(64) NOT NULL DEFAULT '未分类',
  `status` ENUM('active', 'paused') NOT NULL DEFAULT 'active',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_companies_name` (`name`),
  KEY `idx_companies_industry` (`industry`),
  KEY `idx_companies_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. 关键词表
CREATE TABLE IF NOT EXISTS `keywords` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `word` VARCHAR(128) NOT NULL,
  `category` ENUM('green', 'project') NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_keywords_word` (`word`),
  KEY `idx_keywords_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. 商机表
CREATE TABLE IF NOT EXISTS `opportunities` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `company_id` INT UNSIGNED NOT NULL,
  `published_at` DATETIME NOT NULL,
  `type` VARCHAR(64) NOT NULL,
  `stage` VARCHAR(64) NOT NULL,
  `keywords_matched` JSON NOT NULL,
  `summary` TEXT NOT NULL,
  `url` VARCHAR(512) DEFAULT NULL,
  `priority` ENUM('high', 'medium', 'low') NOT NULL DEFAULT 'medium',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_opportunities_company_id` (`company_id`),
  KEY `idx_opportunities_published_at` (`published_at`),
  KEY `idx_opportunities_type` (`type`),
  KEY `idx_opportunities_stage` (`stage`),
  KEY `idx_opportunities_priority` (`priority`),
  CONSTRAINT `fk_opportunities_company`
    FOREIGN KEY (`company_id`) REFERENCES `companies`(`id`)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. 数据源表（供爬虫与 NLP 使用）
CREATE TABLE IF NOT EXISTS `data_sources` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `company_id` INT UNSIGNED DEFAULT NULL,
  `source_type` ENUM('company_website', 'rss', 'news_site') NOT NULL,
  `name` VARCHAR(255) NOT NULL,
  `url` VARCHAR(512) NOT NULL,
  `crawl_interval_minutes` INT NOT NULL DEFAULT 1440,
  `enabled` TINYINT(1) NOT NULL DEFAULT 1,
  `last_crawled_at` DATETIME DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_data_sources_company_id` (`company_id`),
  KEY `idx_data_sources_source_type` (`source_type`),
  KEY `idx_data_sources_enabled` (`enabled`),
  CONSTRAINT `fk_data_sources_company`
    FOREIGN KEY (`company_id`) REFERENCES `companies`(`id`)
    ON UPDATE CASCADE
    ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 系统设置表
CREATE TABLE IF NOT EXISTS `settings` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `key` VARCHAR(128) NOT NULL,
  `value` TEXT DEFAULT NULL,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_settings_key` (`key`),
  KEY `idx_settings_key` (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

