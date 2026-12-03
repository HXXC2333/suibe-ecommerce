-- SUIBE 电商平台数据库脚本
-- 用法（MySQL 8.0）：mysql -u root -p < back/schema.sql

CREATE DATABASE IF NOT EXISTS `user_acc`
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE `user_acc`;

CREATE TABLE IF NOT EXISTS `users` (
    `id`        INT          NOT NULL AUTO_INCREMENT COMMENT '用户编号',
    `user_name` VARCHAR(45)  NOT NULL COMMENT '用户名',
    `password`  VARCHAR(255) NOT NULL COMMENT '密码哈希（Werkzeug scrypt）',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_users_user_name` (`user_name`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '用户表';
