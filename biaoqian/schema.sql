CREATE DATABASE IF NOT EXISTS biaoqian_system DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE biaoqian_system;

CREATE TABLE `user` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `username` VARCHAR(50) NOT NULL UNIQUE,
  `password` VARCHAR(100) NOT NULL,
  `nickname` VARCHAR(50),
  `avatar` VARCHAR(255),
  `email` VARCHAR(100),
  `phone` VARCHAR(20),
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

CREATE TABLE `admin` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `username` VARCHAR(50) NOT NULL UNIQUE,
  `password` VARCHAR(100) NOT NULL,
  `nickname` VARCHAR(50),
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='管理员表';

CREATE TABLE `category` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `name` VARCHAR(50) NOT NULL,
  `description` VARCHAR(255),
  `sort_order` INT DEFAULT 0,
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='分类表';

CREATE TABLE `tag` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `name` VARCHAR(50) NOT NULL,
  `color` VARCHAR(20),
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='标签表';

CREATE TABLE `info` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `title` VARCHAR(200) NOT NULL,
  `content` TEXT,
  `cover_image` VARCHAR(255),
  `category_id` BIGINT,
  `view_count` INT DEFAULT 0,
  `status` TINYINT DEFAULT 1 COMMENT '1:发布 0:草稿',
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`category_id`) REFERENCES `category`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='信息表';

CREATE TABLE `info_tag` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `info_id` BIGINT NOT NULL,
  `tag_id` BIGINT NOT NULL,
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`info_id`) REFERENCES `info`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`tag_id`) REFERENCES `tag`(`id`) ON DELETE CASCADE,
  UNIQUE KEY `uk_info_tag` (`info_id`, `tag_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='信息标签关联表';

CREATE TABLE `favorite` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `user_id` BIGINT NOT NULL,
  `info_id` BIGINT NOT NULL,
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`info_id`) REFERENCES `info`(`id`) ON DELETE CASCADE,
  UNIQUE KEY `uk_user_info` (`user_id`, `info_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='收藏表';

CREATE TABLE `operation_log` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `admin_id` BIGINT,
  `operation` VARCHAR(50),
  `module` VARCHAR(50),
  `content` VARCHAR(500),
  `ip` VARCHAR(50),
  `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`admin_id`) REFERENCES `admin`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='操作日志表';

INSERT INTO `admin` (`username`, `password`, `nickname`) VALUES 
('admin', 'admin123', '系统管理员');

INSERT INTO `user` (`username`, `password`, `nickname`, `email`) VALUES 
('user1', '123456', '测试用户1', 'user1@test.com'),
('user2', '123456', '测试用户2', 'user2@test.com');

INSERT INTO `category` (`name`, `description`, `sort_order`) VALUES 
('技术文章', '技术相关的文章资料', 1),
('学习资源', '各类学习资源分享', 2),
('校园活动', '校园活动信息发布', 3),
('通知公告', '重要通知和公告', 4);

INSERT INTO `tag` (`name`, `color`) VALUES 
('Java', '#ff6b6b'),
('Python', '#4ecdc4'),
('前端', '#45b7d1'),
('后端', '#96ceb4'),
('数据库', '#ffeaa7'),
('算法', '#dfe6e9'),
('重要', '#fd79a8'),
('推荐', '#fdcb6e');

INSERT INTO `info` (`title`, `content`, `category_id`, `status`) VALUES 
('Spring Boot入门教程', 'Spring Boot是一个快速开发框架，简化了Spring应用的初始搭建和开发过程...', 1, 1),
('MySQL数据库优化技巧', '数据库优化是提升系统性能的关键，本文介绍几种常用的MySQL优化方法...', 1, 1),
('Python数据分析实战', '使用Python进行数据分析，包括pandas、numpy等库的使用...', 2, 1),
('校园篮球赛报名通知', '本学期篮球赛即将开始，欢迎各班级组队报名参加...', 3, 1),
('图书馆开放时间调整通知', '因系统升级，图书馆开放时间将做如下调整...', 4, 1);

INSERT INTO `info_tag` (`info_id`, `tag_id`) VALUES 
(1, 1), (1, 4),
(2, 1), (2, 5),
(3, 2), (3, 8),
(4, 7), 
(5, 7);

INSERT INTO `favorite` (`user_id`, `info_id`) VALUES 
(1, 1), (1, 3), (2, 2);

