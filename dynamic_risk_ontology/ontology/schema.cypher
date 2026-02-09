// ============================================
// Dynamic Risk Ontology - Neo4j 初始化脚本
// ============================================

// === 清理现有数据（仅开发环境） ===
// 警告：生产环境请注释掉此部分
// MATCH (n) DETACH DELETE n;

// === 创建约束 ===

// Entity 约束
CREATE CONSTRAINT entity_id_unique IF NOT EXISTS
FOR (e:Entity) REQUIRE e.id IS UNIQUE;

// Asset 约束
CREATE CONSTRAINT asset_id_unique IF NOT EXISTS
FOR (a:Asset) REQUIRE a.id IS UNIQUE;

// Event 约束
CREATE CONSTRAINT event_id_unique IF NOT EXISTS
FOR (ev:Event) REQUIRE ev.id IS UNIQUE;

// Document 约束
CREATE CONSTRAINT document_id_unique IF NOT EXISTS
FOR (d:Document) REQUIRE d.id IS UNIQUE;

// Issuer 约束
CREATE CONSTRAINT issuer_id_unique IF NOT EXISTS
FOR (i:Issuer) REQUIRE i.id IS UNIQUE;

// User 约束
CREATE CONSTRAINT user_id_unique IF NOT EXISTS
FOR (u:User) REQUIRE u.id IS UNIQUE;

CREATE CONSTRAINT user_email_unique IF NOT EXISTS
FOR (u:User) REQUIRE u.email IS UNIQUE;

// Task 约束
CREATE CONSTRAINT task_id_unique IF NOT EXISTS
FOR (t:Task) REQUIRE t.id IS UNIQUE;

// === 创建索引 ===

// 状态索引（用于查询待审核项）
CREATE INDEX entity_status IF NOT EXISTS FOR (e:Entity) ON (e.status);
CREATE INDEX event_status IF NOT EXISTS FOR (ev:Event) ON (ev.status);
CREATE INDEX document_status IF NOT EXISTS FOR (d:Document) ON (d.status);
CREATE INDEX task_status IF NOT EXISTS FOR (t:Task) ON (t.task_status);

// 时间索引
CREATE INDEX event_timestamp IF NOT EXISTS FOR (ev:Event) ON (ev.timestamp);
CREATE INDEX task_created_date IF NOT EXISTS FOR (t:Task) ON (t.created_date);

// 类型索引
CREATE INDEX entity_type IF NOT EXISTS FOR (e:Entity) ON (e.entity_type);
CREATE INDEX event_type IF NOT EXISTS FOR (ev:Event) ON (ev.event_type);

// 名称索引（用于全文搜索）
CREATE INDEX entity_name IF NOT EXISTS FOR (e:Entity) ON (e.name);

// === 创建初始数据 ===

// 1. 创建系统用户
MERGE (u1:User {
    id: 'system',
    name: 'System',
    email: 'system@dro.local',
    role: 'admin',
    status: 'approved',
    is_active: true,
    created_by: 'system',
    created_at: datetime()
});

// 2. 创建示例分析师
MERGE (u2:User {
    id: 'analyst_001',
    name: '张三',
    email: 'zhangsan@example.com',
    role: 'analyst',
    status: 'approved',
    is_active: true,
    created_by: 'system',
    created_at: datetime()
});

MERGE (u3:User {
    id: 'manager_001',
    name: '李四',
    email: 'lisi@example.com',
    role: 'manager',
    status: 'approved',
    is_active: true,
    created_by: 'system',
    created_at: datetime()
});

// 3. 创建示例发布方
MERGE (issuer1:Issuer {
    id: 'issuer_csrc',
    name: '证监会',
    issuer_type: '监管机构',
    credibility_score: 1.0,
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
});

MERGE (issuer2:Issuer {
    id: 'issuer_sp',
    name: '标准普尔',
    issuer_type: '评级机构',
    credibility_score: 0.95,
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
});

MERGE (issuer3:Issuer {
    id: 'issuer_news',
    name: '财经新闻社',
    issuer_type: '新闻媒体',
    credibility_score: 0.8,
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
});

// 4. 创建示例客户实体
MERGE (entity1:Entity {
    id: 'entity_client_a',
    name: 'XX科技有限公司',
    entity_type: '客户',
    industry: '科技',
    location: '深圳',
    registered_capital: 50000000.0,
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
});

MERGE (entity2:Entity {
    id: 'entity_client_b',
    name: 'YY制造股份有限公司',
    entity_type: '客户',
    industry: '制造业',
    location: '东莞',
    registered_capital: 100000000.0,
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
});

// 5. 创建示例关联方
MERGE (entity3:Entity {
    id: 'entity_counter_x',
    name: 'ZZ控股集团（上市公司）',
    entity_type: '关联方',
    industry: '金融',
    location: '上海',
    registered_capital: 500000000.0,
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
});

// 6. 创建示例资产
MERGE (asset1:Asset {
    id: 'asset_loan_001',
    asset_type: '贷款',
    amount: 10000000.0,
    currency: 'CNY',
    interest_rate: 0.045,
    credit_rating: 'AA',
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
});

// 7. 创建关系
MATCH (c:Entity {id: 'entity_client_a'}), (a:Asset {id: 'asset_loan_001'})
MERGE (c)-[:OWNS_ASSET {
    role: '借款人',
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
}]->(a);

// 担保关系：关联方为客户提供担保
MATCH (counter:Entity {id: 'entity_counter_x'}), (client:Entity {id: 'entity_client_a'})
MERGE (counter)-[:HAS_RELATIONSHIP {
    relationship_type: '担保',
    amount: 20000000.0,
    start_date: date('2024-01-01'),
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
}]->(client);

// 股权关系：关联方持有客户股权
MATCH (counter:Entity {id: 'entity_counter_x'}), (client:Entity {id: 'entity_client_b'})
MERGE (counter)-[:HAS_RELATIONSHIP {
    relationship_type: '股权穿透',
    percentage: 30.0,
    start_date: date('2023-06-01'),
    status: 'approved',
    created_by: 'system',
    created_at: datetime()
}]->(client);

// === 创建示例事件（用于测试） ===

MERGE (event1:Event {
    id: 'event_demo_001',
    event_type: '盈利预警',
    title: 'ZZ控股集团发布2024年度盈利预警',
    description: 'ZZ控股集团预计2024年度净利润将出现大幅下滑，预计亏损5000万元',
    timestamp: datetime('2024-11-01T10:00:00'),
    amount: -50000000.0,
    severity: 0.8,
    source_url: 'https://example.com/news/demo001',
    status: 'pending',
    created_by: 'llm_ingestor_v1',
    created_at: datetime()
});

MATCH (event:Event {id: 'event_demo_001'}), (entity:Entity {id: 'entity_counter_x'})
MERGE (event)-[:ACTED_ON {
    impact_type: '直接',
    status: 'pending',
    created_by: 'llm_ingestor_v1',
    created_at: datetime()
}]->(entity);

MATCH (event:Event {id: 'event_demo_001'}), (issuer:Issuer {id: 'issuer_news'})
MERGE (event)-[:ISSUED_BY {
    status: 'pending',
    created_by: 'llm_ingestor_v1',
    created_at: datetime()
}]->(issuer);

// === 查询验证 ===

// 查询所有节点类型和数量
MATCH (n) 
RETURN labels(n) as NodeType, count(*) as Count
ORDER BY Count DESC;

// 查询所有关系类型和数量
MATCH ()-[r]->() 
RETURN type(r) as RelationType, count(*) as Count
ORDER BY Count DESC;

// 查询待审核的事件
MATCH (e:Event {status: 'pending'})
RETURN e.id, e.title, e.event_type, e.timestamp
ORDER BY e.timestamp DESC;

// === 性能优化提示 ===
// 1. 定期执行 CALL db.stats.clear() 清理统计缓存
// 2. 使用 PROFILE 分析慢查询
// 3. 考虑为高频查询路径创建复合索引
// 4. 定期备份：CALL apoc.export.graphml.all("backup.graphml", {})
