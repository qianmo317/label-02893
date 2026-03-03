CREATE TABLE IF NOT EXISTS server_application (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    applicant_name VARCHAR(64) NOT NULL COMMENT '申请人姓名',
    department VARCHAR(128) NOT NULL COMMENT '申请部门',
    contact_email VARCHAR(128) NOT NULL COMMENT '联系邮箱',
    contact_phone VARCHAR(32) NOT NULL COMMENT '联系电话',
    project_name VARCHAR(128) NOT NULL COMMENT '项目名称',
    project_description TEXT NOT NULL COMMENT '项目/系统描述',
    data_level VARCHAR(32) NOT NULL COMMENT '数据等级/敏感级别',
    availability_requirement VARCHAR(128) NOT NULL COMMENT '可用性与容灾要求',
    concurrency_estimate INT NOT NULL COMMENT '预估并发数',
    data_volume_estimate_gb INT NOT NULL COMMENT '数据量估算(GB)',
    external_network_needed TINYINT(1) NOT NULL COMMENT '是否需要外网访问',
    external_audience_desc VARCHAR(255) DEFAULT NULL COMMENT '外网访问对象描述',
    database_type_preference VARCHAR(64) DEFAULT NULL COMMENT '数据库类型偏好',
    generated_plan JSON NULL COMMENT '生成的服务器配置方案(JSON)',
    status VARCHAR(32) NOT NULL DEFAULT 'DRAFT' COMMENT '申请单状态',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='政务云服务器申请单';

CREATE TABLE IF NOT EXISTS operation_log (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    operation_type VARCHAR(32) NOT NULL COMMENT '操作类型(CREATE/UPDATE/DELETE)',
    entity_type VARCHAR(64) NOT NULL COMMENT '实体类型',
    entity_id BIGINT NOT NULL COMMENT '实体主键',
    operator VARCHAR(64) DEFAULT NULL COMMENT '操作人',
    details TEXT DEFAULT NULL COMMENT '操作详情',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志';

