-- SUIBE 电商平台数据库脚本（可重复执行）
-- 用法（MySQL 8.0）：mysql -u root -p < back/schema.sql
-- 已有库升级：mysql -u root -p < back/migrations/001_products_cart.sql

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

CREATE TABLE IF NOT EXISTS `products` (
    `id`          INT            NOT NULL AUTO_INCREMENT COMMENT '商品编号',
    `name`        VARCHAR(120)   NOT NULL COMMENT '商品名称',
    `category`    VARCHAR(32)    NOT NULL COMMENT '分类（学习用品/日用品/衣服/食品/家具/家电/电脑/鞋子/手机）',
    `price`       DECIMAL(10, 2) NOT NULL COMMENT '单价（元）',
    `stock`       INT            NOT NULL DEFAULT 100 COMMENT '库存',
    `image`       VARCHAR(200)   NOT NULL DEFAULT '' COMMENT '图片地址（相对站点根目录）',
    `description` VARCHAR(500)   NOT NULL DEFAULT '' COMMENT '商品描述',
    `created_at`  TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_products_category` (`category`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '商品表';

CREATE TABLE IF NOT EXISTS `cart_items` (
    `id`         INT       NOT NULL AUTO_INCREMENT COMMENT '购物车行编号',
    `user_id`    INT       NOT NULL COMMENT '所属用户',
    `product_id` INT       NOT NULL COMMENT '商品',
    `quantity`   INT       NOT NULL DEFAULT 1 COMMENT '数量',
    `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_cart_user_product` (`user_id`, `product_id`),
    KEY `idx_cart_product` (`product_id`),
    CONSTRAINT `fk_cart_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_cart_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '购物车表';

-- 演示商品（固定 id，重复执行不会重复插入）
INSERT IGNORE INTO `products` (`id`, `name`, `category`, `price`, `stock`, `image`, `description`) VALUES
    (1,  '横线笔记本套装（3 本）', '学习用品', 29.90,  200, '/img/products/p01.jpg', 'A5 尺寸，加厚纸张，适合课堂笔记'),
    (2,  '双层玻璃杯 350ml',       '日用品',   59.00,  120, '/img/products/p02.jpg', '耐热玻璃，带茶隔，办公与居家都合适'),
    (3,  '纯棉连帽卫衣',           '衣服',     169.00, 80,  '/img/products/p03.jpg', '320g 加厚棉，落肩版型，秋冬基础款'),
    (4,  '每日坚果礼盒（30 包）',  '食品',     89.90,  150, '/img/products/p04.jpg', '独立小包装，混合坚果与果干'),
    (5,  '实木书桌 120cm',         '家具',     899.00, 20,  '/img/products/p05.jpg', '橡木贴面，带理线孔，可作电脑桌'),
    (6,  '静音加湿器 4L',          '家电',     199.00, 60,  '/img/products/p06.jpg', '夜间模式噪音低于 30 分贝，适合卧室'),
    (7,  '87 键机械键盘',          '电脑',     329.00, 45,  '/img/products/p07.jpg', '茶轴，白光背光，支持有线连接'),
    (8,  '轻量跑步鞋',             '鞋子',     459.00, 70,  '/img/products/p08.jpg', '网面透气，中底回弹，日常慢跑'),
    (9,  '快充数据线 1.5m',        '手机',     39.90,  300, '/img/products/p09.jpg', '支持 66W 快充，编织线身耐弯折'),
    (10, '中性笔 12 支装',         '学习用品', 19.90,  500, '/img/products/p10.jpg', '0.5mm 黑色墨水，书写顺滑');
