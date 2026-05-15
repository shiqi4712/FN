-- ============================================
-- 数据库初始化脚本（备用）
-- 注意：系统启动时会通过 SQLAlchemy 自动建表并初始化数据
-- 此脚本仅用于手动初始化或参考
-- ============================================

USE objection_system;

-- 管理员账号表
CREATE TABLE IF NOT EXISTS admin_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(50) DEFAULT '',
    role ENUM('admin', 'operator') DEFAULT 'operator',
    is_active TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 老师账号表
CREATE TABLE IF NOT EXISTS teachers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(50) NOT NULL,
    phone VARCHAR(20) DEFAULT '',
    campus VARCHAR(100) DEFAULT '',
    group_name VARCHAR(100) DEFAULT '',
    role ENUM('teacher', 'leader') DEFAULT 'teacher',
    is_active TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 异议类型表
CREATE TABLE IF NOT EXISTS objection_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stage ENUM('课前', '课中', '结转') NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    sort_order INT DEFAULT 0,
    is_active TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 话术库表
CREATE TABLE IF NOT EXISTS scripts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stage ENUM('课前', '课中', '结转') NOT NULL,
    objection_type_id INT,
    emotion_tag ENUM('平和', '焦虑', '抵触') DEFAULT '平和',
    content TEXT NOT NULL,
    key_logic TEXT,
    taboo TEXT,
    upgrade_strategy TEXT,
    target_campus VARCHAR(100) DEFAULT '',
    score DECIMAL(3,2) DEFAULT 5.00,
    use_count INT DEFAULT 0,
    reference_count INT DEFAULT 0,
    is_active TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (objection_type_id) REFERENCES objection_types(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 话术反馈记录表
CREATE TABLE IF NOT EXISTS script_feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    script_id INT NOT NULL,
    teacher_id INT NOT NULL,
    is_copied TINYINT(1) DEFAULT 0,
    is_referenced TINYINT(1) DEFAULT 0,
    resolution_status ENUM('已解决', '未解决') DEFAULT NULL,
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (script_id) REFERENCES scripts(id),
    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 插入默认异议类型示例
INSERT INTO objection_types (stage, name, description, sort_order) VALUES
('课前', '试听未报', '家长带孩子试听后，未立即报名付费', 1),
('课前', '课程规划争议', '家长对课程安排、级别划分有异议', 2),
('课中', '出勤率低', '孩子经常缺课或迟到，家长不重视', 3),
('课中', '学习效果质疑', '家长认为学习进步不明显，怀疑课程价值', 4),
('课中', '低意向/退课', '家长表达退课或暂停上课的意向', 5),
('课中', '师生匹配问题', '家长对授课老师不满意，要求更换', 6),
('结转', '续费犹豫', '到期前家长对是否续费持观望态度', 7),
('结转', '竞品对比', '家长在多家机构之间比较，摇摆不定', 8),
('结转', '价格敏感', '家长认为课程价格偏高，希望优惠', 9),
('结转', '长期价值疑虑', '家长质疑编程学习的长期价值和必要性', 10);

-- 插入示例话术
INSERT INTO scripts (stage, objection_type_id, emotion_tag, content, key_logic, taboo, upgrade_strategy) VALUES
('结转', 9, '焦虑', '家长您好，我完全理解您对投入的关注。我们最近刚好有一个老生专属回馈计划，如果您本周内确认续费，可以锁定当前的优惠价格，同时赠送2节专项提升课。',
 '利用限时优惠制造紧迫感，同时用赠课提升价值感',
 '不要一上来就降价，也不要承诺无法兑现的长期折扣',
 '如果价格仍是障碍，可申请分期付款或赠送实物编程教具'),
('课中', 4, '抵触', '家长您好，学习编程和学语言一样，有沉默期是正常的。我可以把{孩子姓名}最近3节课的代码作品和知识点掌握报告发给您，其实{孩子姓名}在逻辑结构上的进步已经非常明显了。',
 '用具体数据和作品替代主观感受，降低家长的焦虑',
 '不要反驳家长的感受，也不要空口说"孩子很优秀"',
 '如果家长仍不认可，可安排一次1对1的学习成果展示课，由教学主管亲自沟通');
