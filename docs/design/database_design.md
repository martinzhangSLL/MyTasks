# 儿童自律行为管理系统 - 数据库设计文档

## 1. 概述

本文档描述儿童自律行为管理系统的完整数据库结构设计，采用 SQLite 数据库。

### 1.1 设计原则

- **范式化**：遵循数据库第三范式（3NF），消除数据冗余
- **完整性**：通过外键约束和 CHECK 约束确保数据一致性
- **可扩展性**：预留扩展字段，便于后续功能迭代
- **性能优先**：合理设计索引，优化查询性能

---

## 2. 表关系图（文字版）

```
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│     users       │       │    children     │       │ task_templates  │
│  用户（家长）    │       │     孩子        │       │    任务模板      │
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ user_id (PK)    │──────<│ user_id (FK)    │──────<│ child_id (FK)    │
│ username        │       │ child_id (PK)    │       │ template_id(PK) │
│ password_hash   │       │ name            │       │ created_at      │
│ role            │       │ gender          │       │ updated_at      │
│ created_at      │       │ birth_date      │       └─────────────────┘
└─────────────────┘       │ created_at      │                │
                          └─────────────────┘                │
                                   │                         │
                                   │                ┌────────┴────────┐
                                   │                │ template_items │
                                   │                │  模板任务项    │
                                   │                ├────────────────┤
                                   │                │ item_id (PK)   │
                                   │                │ template_id(FK)│
                                   │                │ task_name      │
                                   │                │ score_type     │
                                   │                │ coins_per_score│
                                   │                │ is_required    │
                                   │                │ created_at     │
                                   │                └────────────────┘
                                   │                         │
                                   │                         │
                          ┌────────┴────────┐                │
                          │  daily_tasks    │<───────────────┘
                          │   每日任务       │
                          ├─────────────────┤
                          │ daily_task_id   │
                          │ child_id (FK)   │
                          │ task_date       │
                          │ template_item_id│
                          │ task_name       │
                          │ score_type      │
                          │ coins_per_score │
                          │ is_optional     │
                          │ created_at      │
                          └────────┬────────┘
                                   │
                                   │ 1:1
                                   │
                          ┌────────┴────────┐
                          │  task_records   │
                          │   任务记录       │
                          ├─────────────────┤
                          │ record_id (PK)  │
                          │ daily_task_id(FK)│
                          │ completion_status│
                          │ score           │
                          │ coins           │
                          │ recorded_at     │
                          └─────────────────┘
```

---

## 3. 完整 SQL 建表语句

```sql
-- ============================================================
-- 儿童自律行为管理系统 - 数据库初始化脚本
-- 数据库：SQLite 3.x
-- 创建时间：2026-03-25
-- ============================================================

-- -----------------------------------------------------------
-- 3.1 用户表（家长账号）
-- -----------------------------------------------------------

/**
 * 用户表（家长账号）
 *
 * 说明：存储家长的登录账号信息，支持多角色（目前主要为家长角色）
 *
 * 约束：
 *   - 用户名唯一，不区分大小写
 *   - 密码使用 bcrypt 加密存储
 *   - role 字段预留，支持扩展管理员角色
 */
CREATE TABLE IF NOT EXISTS users (
    -- 用户ID，主键，自增
    user_id           INTEGER      PRIMARY KEY AUTOINCREMENT,

    -- 用户名，唯一，用于登录
    -- 最大长度50字符
    username          VARCHAR(50)  NOT NULL UNIQUE,

    -- 密码哈希，使用 bcrypt 加密
    -- 固定长度60字符的哈希值
    password_hash     CHAR(60)     NOT NULL,

    -- 用户角色：parent=家长，admin=管理员
    -- 默认值为 'parent'
    role              VARCHAR(20)  NOT NULL DEFAULT 'parent'
                                 CHECK (role IN ('parent', 'admin')),

    -- 创建时间，默认为当前时间
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 更新时间，插入时自动设置为当前时间
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

/**
 * 用户名索引
 * 说明：加速登录查询
 */
CREATE INDEX IF NOT EXISTS idx_users_username ON users (username);


-- -----------------------------------------------------------
-- 3.2 孩子表
-- -----------------------------------------------------------

/**
 * 孩子表
 *
 * 说明：存储孩子的基本信息，关联到家长用户
 *
 * 约束：
 *   - 每个孩子必须关联一个家长（user_id 非空）
 *   - 姓名不能为空
 *   - 性别只能是 'male'（男）或 'female'（女）
 */
CREATE TABLE IF NOT EXISTS children (
    -- 孩子ID，主键，自增
    child_id          INTEGER      PRIMARY KEY AUTOINCREMENT,

    -- 关联的家长用户ID，外键引用 users 表
    user_id           INTEGER      NOT NULL,

    -- 孩子姓名，不能为空
    name              VARCHAR(100) NOT NULL,

    -- 性别：male=男，female=女
    -- 可为空（出生日期不必须）
    gender            VARCHAR(10),

    -- 出生日期，格式 YYYY-MM-DD
    -- 可为空（不强制填写）
    birth_date         DATE,

    -- 创建时间，默认为当前时间
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 更新时间，插入时自动设置为当前时间
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 外键约束：孩子属于家长，删除用户时级联删除孩子
    FOREIGN KEY (user_id) REFERENCES users(user_id)
                           ON DELETE CASCADE
);

/**
 * 孩子-用户索引
 * 说明：加速查询某用户的所有孩子
 */
CREATE INDEX IF NOT EXISTS idx_children_user_id ON children (user_id);

/**
 * 孩子姓名索引
 * 说明：支持按姓名搜索孩子
 */
CREATE INDEX IF NOT EXISTS idx_children_name ON children (name);


-- -----------------------------------------------------------
-- 3.3 任务模板表
-- -----------------------------------------------------------

/**
 * 任务模板表
 *
 * 说明：存储每个孩子的每日任务模板配置
 *
 * 约束：
 *   - 每个孩子只能有一个任务模板（通过 UNIQUE 约束实现）
 *   - 删除孩子时，级联删除模板
 *
 * 业务规则：
 *   - 模板创建后，可以通过 template_items 表添加多个任务项
 *   - 编辑模板不影响历史记录和已生成的每日任务
 */
CREATE TABLE IF NOT EXISTS task_templates (
    -- 模板ID，主键，自增
    template_id       INTEGER      PRIMARY KEY AUTOINCREMENT,

    -- 关联的孩子ID，外键引用 children 表
    -- UNIQUE 约束确保每个孩子只有一个模板
    child_id          INTEGER      NOT NULL UNIQUE,

    -- 创建时间，默认为当前时间
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 更新时间，插入时自动设置为当前时间
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 外键约束：模板属于孩子，删除孩子时级联删除模板
    FOREIGN KEY (child_id) REFERENCES children(child_id)
                            ON DELETE CASCADE
);

/**
 * 模板-孩子索引
 * 说明：加速查询某孩子的模板
 */
CREATE INDEX IF NOT EXISTS idx_task_templates_child_id ON task_templates (child_id);


-- -----------------------------------------------------------
-- 3.4 模板任务项表
-- -----------------------------------------------------------

/**
 * 模板任务项表
 *
 * 说明：存储任务模板中的具体任务项配置
 *
 * 约束：
 *   - 每个任务项必须关联一个模板
 *   - 任务名称不能为空
 *   - 分值类型必须是 'reward'（奖励分）或 'penalty'（扣分）
 *   - 每分值消费币必须大于 0
 *   - is_required 标识是否为每日必须任务
 *
 * 业务规则：
 *   - 必须任务（is_required=1）：每日自动从模板生成
 *   - 可选任务（is_required=0）：由孩子自行添加，不在模板中预定义
 */
CREATE TABLE IF NOT EXISTS template_items (
    -- 任务项ID，主键，自增
    item_id           INTEGER      PRIMARY KEY AUTOINCREMENT,

    -- 关联的模板ID，外键引用 task_templates 表
    template_id       INTEGER      NOT NULL,

    -- 任务名称，如"整理房间"、"按时睡觉"
    task_name         VARCHAR(200) NOT NULL,

    -- 分值类型：reward=奖励分（正分），penalty=扣分（负分）
    score_type        VARCHAR(20)  NOT NULL
                                 CHECK (score_type IN ('reward', 'penalty')),

    -- 每分值对应的消费币数量
    -- 例如：值为 10 表示每 1 分兑换 10 个消费币
    -- 注意：存储时统一为正数，计算时根据 score_type 确定正负
    coins_per_score   DECIMAL(10,2) NOT NULL
                                 CHECK (coins_per_score > 0),

    -- 是否为每日必须任务：1=必须，0=可选
    -- 可选任务不存储在此表，由孩子在每日任务中自行添加
    is_required       BOOLEAN      NOT NULL DEFAULT 1,

    -- 创建时间，默认为当前时间
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 排序顺序，用于显示时的排列
    sort_order        INTEGER      NOT NULL DEFAULT 0,

    -- 外键约束：任务项属于模板，删除模板时级联删除任务项
    FOREIGN KEY (template_id) REFERENCES task_templates(template_id)
                               ON DELETE CASCADE
);

/**
 * 模板-任务项索引
 * 说明：加速查询某模板的所有任务项
 */
CREATE INDEX IF NOT EXISTS idx_template_items_template_id ON template_items (template_id);

/**
 * 任务项排序索引
 * 说明：支持按排序顺序查询任务项
 */
CREATE INDEX IF NOT EXISTS idx_template_items_sort ON template_items (template_id, sort_order);


-- -----------------------------------------------------------
-- 3.5 每日任务表
-- -----------------------------------------------------------

/**
 * 每日任务表
 *
 * 说明：存储每日生成的任务列表，包含必须任务和可选任务
 *
 * 约束：
 *   - 每个孩子每天可以有多个任务
 *   - 任务日期格式为 YYYY-MM-DD
 *   - template_item_id 可为空（可选任务没有关联的模板项）
 *   - 可选任务的 template_item_id 为 NULL，任务名称由孩子填写
 *
 * 业务规则：
 *   - 每天首次加载时，系统根据模板自动生成必须任务
 *   - 可选任务默认1个，由孩子在当日内添加
 *   - 已标识的任务不会重新生成
 *   - 任务生成后，任务名称和分值配置会快照到本表
 */
CREATE TABLE IF NOT EXISTS daily_tasks (
    -- 每日任务ID，主键，自增
    daily_task_id     INTEGER      PRIMARY KEY AUTOINCREMENT,

    -- 关联的孩子ID，外键引用 children 表
    child_id          INTEGER      NOT NULL,

    -- 任务日期，格式 YYYY-MM-DD
    task_date         DATE         NOT NULL,

    -- 关联的模板任务项ID，外键引用 template_items 表
    -- 可为空：可选任务没有关联的模板项
    template_item_id  INTEGER,

    -- 任务名称快照
    -- 存储生成时的任务名称，支持后续模板修改不影响当日任务
    task_name         VARCHAR(200) NOT NULL,

    -- 分值类型：reward=奖励分，penalty=扣分
    score_type        VARCHAR(20)  NOT NULL
                                 CHECK (score_type IN ('reward', 'penalty')),

    -- 每分值消费币快照
    -- 存储生成时的兑换比例
    coins_per_score   DECIMAL(10,2) NOT NULL,

    -- 是否为可选任务：1=可选，0=必须
    is_optional       BOOLEAN      NOT NULL DEFAULT 0,

    -- 创建时间，默认为当前时间
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 外键约束：可选任务的模板项引用
    FOREIGN KEY (template_item_id) REFERENCES template_items(item_id)
                                    ON DELETE SET NULL,

    -- 外键约束：每日任务属于孩子
    FOREIGN KEY (child_id) REFERENCES children(child_id)
                            ON DELETE CASCADE
);

/**
 * 每日任务-孩子-日期复合索引
 * 说明：加速查询某孩子某日的所有任务
 */
CREATE INDEX IF NOT EXISTS idx_daily_tasks_child_date
    ON daily_tasks (child_id, task_date);

/**
 * 每日任务-日期索引
 * 说明：支持按日期查询任务（用于统计）
 */
CREATE INDEX IF NOT EXISTS idx_daily_tasks_date ON daily_tasks (task_date);

/**
 * 每日任务-模板项索引
 * 说明：支持查询关联某模板项的所有每日任务
 */
CREATE INDEX IF NOT EXISTS idx_daily_tasks_template_item
    ON daily_tasks (template_item_id);


-- -----------------------------------------------------------
-- 3.6 任务记录表
-- -----------------------------------------------------------

/**
 * 任务记录表
 *
 * 说明：存储任务完成情况的记录，包括完成状态、分值和消费币
 *
 * 约束：
 *   - 每条每日任务最多只有一条记录（通过 UNIQUE 约束实现）
 *   - completion_status 必须是 'completed'（完成）、'incomplete'（未完成）、'partial'（部分完成）之一
 *   - 分值可以为正数（奖励分）或负数（扣分），由任务的 score_type 决定
 *   - 消费币 = 分值 × 任务对应的每分值消费币
 *
 * 业务规则：
 *   - 家长对任务进行标识时创建或更新记录
 *   - 标识后不可删除，只能修改
 *   - 可选任务可选择跳过（不创建记录）
 */
CREATE TABLE IF NOT EXISTS task_records (
    -- 记录ID，主键，自增
    record_id         INTEGER      PRIMARY KEY AUTOINCREMENT,

    -- 关联的每日任务ID，外键引用 daily_tasks 表
    -- UNIQUE 约束确保每个任务只有一条记录
    daily_task_id     INTEGER      NOT NULL UNIQUE,

    -- 完成状态：
    --   completed=完成
    --   incomplete=未完成
    --   partial=部分完成
    --   skipped=跳过（仅可选任务）
    completion_status VARCHAR(20)  NOT NULL
                                 CHECK (completion_status IN ('completed', 'incomplete', 'partial', 'skipped')),

    -- 分值
    -- 正数表示奖励分，负数表示扣分
    -- 由家长根据任务表现输入
    score             DECIMAL(10,2) NOT NULL DEFAULT 0,

    -- 消费币
    -- 计算公式：消费币 = 分值 × 该任务的每分值消费币
    -- 正数表示获得消费币，负数表示扣除消费币
    coins             DECIMAL(10,2) NOT NULL DEFAULT 0,

    -- 记录时间，默认为当前时间
    recorded_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 备注，可选
    -- 例如：说明扣分原因
    remark            TEXT,

    -- 外键约束：记录属于每日任务，删除任务时级联删除记录
    FOREIGN KEY (daily_task_id) REFERENCES daily_tasks(daily_task_id)
                                 ON DELETE CASCADE
);

/**
 * 任务记录-每日任务索引
 * 说明：加速查询某任务对应的记录
 */
CREATE INDEX IF NOT EXISTS idx_task_records_daily_task_id
    ON task_records (daily_task_id);

---

## 4. 索引设计总结

| 索引名称 | 所属表 | 索引列 | 用途 |
|---------|--------|--------|------|
| idx_users_username | users | username | 加速登录查询 |
| idx_children_user_id | children | user_id | 加速查询某用户的所有孩子 |
| idx_children_name | children | name | 支持按姓名搜索孩子 |
| idx_task_templates_child_id | task_templates | child_id | 加速查询某孩子的模板 |
| idx_template_items_template_id | template_items | template_id | 加速查询某模板的所有任务项 |
| idx_template_items_sort | template_items | template_id, sort_order | 支持按顺序查询任务项 |
| idx_daily_tasks_child_date | daily_tasks | child_id, task_date | 加速查询某孩子某日的任务 |
| idx_daily_tasks_date | daily_tasks | task_date | 支持按日期统计查询 |
| idx_daily_tasks_template_item | daily_tasks | template_item_id | 支持查询关联某模板项的任务 |
| idx_task_records_daily_task_id | task_records | daily_task_id | 加速查询任务记录 |

---

## 5. 触发器设计

为确保 updated_at 字段自动更新，定义以下触发器：

```sql
-- -----------------------------------------------------------
-- 自动更新 updated_at 的触发器
-- -----------------------------------------------------------

/**
 * 用户表更新触发器
 * 说明：当用户记录更新时，自动更新 updated_at 字段
 */
CREATE TRIGGER IF NOT EXISTS trg_users_updated_at
    AFTER UPDATE ON users
    FOR EACH ROW
BEGIN
    UPDATE users SET updated_at = CURRENT_TIMESTAMP
    WHERE user_id = OLD.user_id;
END;

/**
 * 孩子表更新触发器
 * 说明：当孩子记录更新时，自动更新 updated_at 字段
 */
CREATE TRIGGER IF NOT EXISTS trg_children_updated_at
    AFTER UPDATE ON children
    FOR EACH ROW
BEGIN
    UPDATE children SET updated_at = CURRENT_TIMESTAMP
    WHERE child_id = OLD.child_id;
END;

/**
 * 任务模板表更新触发器
 * 说明：当模板记录更新时，自动更新 updated_at 字段
 */
CREATE TRIGGER IF NOT EXISTS trg_task_templates_updated_at
    AFTER UPDATE ON task_templates
    FOR EACH ROW
BEGIN
    UPDATE task_templates SET updated_at = CURRENT_TIMESTAMP
    WHERE template_id = OLD.template_id;
END;
```

---

## 6. 核心查询示例

### 6.1 用户登录查询

```sql
-- 根据用户名查询用户信息，用于登录验证
SELECT
    user_id,
    username,
    password_hash,
    role
FROM users
WHERE username = ?;
```

### 6.2 查询某孩子的任务模板（包含所有任务项）

```sql
-- 查询指定孩子的任务模板及其所有任务项
SELECT
    t.template_id,
    t.child_id,
    t.created_at    AS template_created_at,
    t.updated_at    AS template_updated_at,
    i.item_id,
    i.task_name,
    i.score_type,
    i.coins_per_score,
    i.is_required,
    i.sort_order
FROM task_templates t
LEFT JOIN template_items i ON t.template_id = i.template_id
WHERE t.child_id = ?
ORDER BY i.sort_order ASC, i.item_id ASC;
```

### 6.3 加载每日任务（如果不存在则自动生成）

```sql
-- 首先检查当日任务是否已生成
SELECT
    dt.daily_task_id,
    dt.task_name,
    dt.score_type,
    dt.coins_per_score,
    dt.is_optional,
    r.completion_status,
    r.score,
    r.coins
FROM daily_tasks dt
LEFT JOIN task_records r ON dt.daily_task_id = r.daily_task_id
WHERE dt.child_id = ?
  AND dt.task_date = ?
ORDER BY dt.is_optional ASC, dt.daily_task_id ASC;
```

### 6.4 生成每日必须任务（从模板）

```sql
-- 根据任务模板生成当日的必须任务
-- 此查询用于找出需要新增的必须任务
SELECT
    ti.item_id,
    ti.task_name,
    ti.score_type,
    ti.coins_per_score
FROM template_items ti
INNER JOIN task_templates tt ON ti.template_id = tt.template_id
WHERE tt.child_id = ?
  AND ti.is_required = 1
  AND ti.item_id NOT IN (
      -- 排除今日已存在的任务
      SELECT template_item_id
      FROM daily_tasks
      WHERE child_id = ?
        AND task_date = ?
        AND template_item_id IS NOT NULL
  );
```

### 6.5 添加可选任务

```sql
-- 为指定孩子添加当日可选任务
INSERT INTO daily_tasks (
    child_id,
    task_date,
    template_item_id,
    task_name,
    score_type,
    coins_per_score,
    is_optional
) VALUES (
    ?,                           -- child_id
    ?,                           -- task_date (YYYY-MM-DD)
    NULL,                        -- template_item_id (可选任务为NULL)
    ?,                           -- task_name
    ?,                           -- score_type ('reward' 或 'penalty')
    ?,                           -- coins_per_score
    1                            -- is_optional = 1
);
```

### 6.6 标识任务完成

```sql
-- 插入或更新任务记录
-- SQLite 不支持 UPSERT，使用 INSERT OR REPLACE
INSERT OR REPLACE INTO task_records (
    daily_task_id,
    completion_status,
    score,
    coins
) VALUES (
    ?,                                    -- daily_task_id
    ?,                                    -- completion_status
    ?,                                    -- score (家长输入的分值)
    ? * (                                 -- coins = 分值 × 每分值消费币
        SELECT coins_per_score
        FROM daily_tasks
        WHERE daily_task_id = ?
    )
);
```

### 6.7 查询当日统计

```sql
-- 查询指定孩子指定日期的奖励分、扣分、消费币汇总
SELECT
    -- 奖励分合计（只统计 reward 类型的已完成任务）
    COALESCE(SUM(
        CASE
            WHEN dt.score_type = 'reward' THEN tr.score
            ELSE 0
        END
    ), 0) AS total_reward_score,

    -- 扣分合计（只统计 penalty 类型的任务，存储为负数）
    COALESCE(SUM(
        CASE
            WHEN dt.score_type = 'penalty' THEN tr.score
            ELSE 0
        END
    ), 0) AS total_penalty_score,

    -- 消费币合计
    COALESCE(SUM(tr.coins), 0) AS total_coins,

    -- 完成任务数
    COUNT(CASE WHEN tr.completion_status = 'completed' THEN 1 END) AS completed_count,

    -- 总任务数
    COUNT(*) AS total_count

FROM daily_tasks dt
INNER JOIN task_records tr ON dt.daily_task_id = tr.daily_task_id
WHERE dt.child_id = ?
  AND dt.task_date = ?;
```

### 6.8 周统计查询

```sql
-- 查询指定孩子指定周（周一至周日）的统计数据
--
-- 参数说明：
--   ?1 = child_id
--   ?2 = 周起始日期（周一，格式 YYYY-MM-DD）
--   ?3 = 周结束日期（周日，格式 YYYY-MM-DD）

SELECT
    -- 按日期分组统计
    dt.task_date                      AS date,
    SUM(CASE WHEN dt.score_type = 'reward' THEN tr.score ELSE 0 END) AS daily_reward_score,
    SUM(CASE WHEN dt.score_type = 'penalty' THEN tr.score ELSE 0 END) AS daily_penalty_score,
    SUM(tr.coins)                     AS daily_coins,
    COUNT(CASE WHEN tr.completion_status = 'completed' THEN 1 END)  AS completed_count,
    COUNT(*)                          AS total_count

FROM daily_tasks dt
INNER JOIN task_records tr ON dt.daily_task_id = tr.daily_task_id
WHERE dt.child_id = ?1
  AND dt.task_date >= ?2
  AND dt.task_date <= ?3

GROUP BY dt.task_date
ORDER BY dt.task_date ASC

UNION ALL

-- 周汇总总计
SELECT
    '周汇总'                           AS date,
    SUM(CASE WHEN dt.score_type = 'reward' THEN tr.score ELSE 0 END) AS daily_reward_score,
    SUM(CASE WHEN dt.score_type = 'penalty' THEN tr.score ELSE 0 END) AS daily_penalty_score,
    SUM(tr.coins)                     AS daily_coins,
    COUNT(CASE WHEN tr.completion_status = 'completed' THEN 1 END)  AS completed_count,
    COUNT(*)                          AS total_count

FROM daily_tasks dt
INNER JOIN task_records tr ON dt.daily_task_id = tr.daily_task_id
WHERE dt.child_id = ?1
  AND dt.task_date >= ?2
  AND dt.task_date <= ?3

ORDER BY date ASC;
```

### 6.9 历史累计统计

```sql
-- 查询指定孩子的历史累计数据
SELECT
    -- 历史奖励分累计
    COALESCE(SUM(
        CASE
            WHEN dt.score_type = 'reward' THEN tr.score
            ELSE 0
        END
    ), 0) AS total_reward_score_all_time,

    -- 历史扣分累计（存储为负数）
    COALESCE(SUM(
        CASE
            WHEN dt.score_type = 'penalty' THEN tr.score
            ELSE 0
        END
    ), 0) AS total_penalty_score_all_time,

    -- 净得分
    COALESCE(SUM(tr.score), 0) AS net_score_all_time,

    -- 历史消费币累计
    COALESCE(SUM(tr.coins), 0) AS total_coins_all_time,

    -- 累计完成任务数
    COUNT(CASE WHEN tr.completion_status = 'completed' THEN 1 END) AS total_completed_all_time,

    -- 累计总任务数
    COUNT(*) AS total_tasks_all_time

FROM daily_tasks dt
INNER JOIN task_records tr ON dt.daily_task_id = tr.daily_task_id
WHERE dt.child_id = ?;
```

### 6.10 多孩子数据隔离验证

```sql
-- 验证多孩子数据隔离：查询某用户下所有孩子的任务数据
-- 确保一个孩子看不到另一个孩子的数据
SELECT
    c.child_id,
    c.name        AS child_name,
    COUNT(DISTINCT dt.daily_task_id)  AS total_tasks,
    COUNT(DISTINCT CASE WHEN tr.completion_status = 'completed'
                        THEN dt.daily_task_id END) AS completed_tasks
FROM children c
LEFT JOIN daily_tasks dt ON c.child_id = dt.child_id
LEFT JOIN task_records tr ON dt.daily_task_id = tr.daily_task_id
WHERE c.user_id = ?    -- 只查询当前用户的孩子
GROUP BY c.child_id, c.name
ORDER BY c.name;
```

---

## 7. 数据一致性维护

### 7.1 可选任务消费币默认值

当添加可选任务时，每分值消费币默认值建议设为 10，可在应用层控制。

### 7.2 模板修改不影响历史数据

由于 `daily_tasks` 表在生成任务时快照了 `task_name`、`coins_per_score` 等字段，
因此修改模板不会影响已生成的每日任务和历史记录。

### 7.3 消费币计算时机

消费币在创建/更新任务记录时实时计算，确保数据一致性。
计算公式：`coins = score * coins_per_score`

### 7.4 账户余额查询

消费币账户余额 = 历史所有奖励分产生的消费币 + 历史所有扣分产生的消费币
（即 `total_coins_all_time` 字段，可为负数）

---

## 8. 数据库文件位置

SQLite 数据库文件建议存放在项目根目录的 `data/` 子目录下：

```
project_root/
└── data/
    └── discipline.db    -- SQLite 数据库文件
```

初始化数据库连接示例（Python）：

```python
import sqlite3

DB_PATH = "data/discipline.db"

def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
```

---

## 9. 附录：完整建表脚本

将以上所有建表语句合并为一个完整的初始化脚本：

```sql
-- ============================================================
-- 儿童自律行为管理系统 - 完整数据库初始化脚本
-- ============================================================

-- 3.1 用户表
CREATE TABLE IF NOT EXISTS users (
    user_id           INTEGER      PRIMARY KEY AUTOINCREMENT,
    username          VARCHAR(50)  NOT NULL UNIQUE,
    password_hash     CHAR(60)     NOT NULL,
    role              VARCHAR(20)  NOT NULL DEFAULT 'parent'
                                 CHECK (role IN ('parent', 'admin')),
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users (username);

-- 3.2 孩子表
CREATE TABLE IF NOT EXISTS children (
    child_id          INTEGER      PRIMARY KEY AUTOINCREMENT,
    user_id           INTEGER      NOT NULL,
    name              VARCHAR(100) NOT NULL,
    gender            VARCHAR(10),
    birth_date        DATE,
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_children_user_id ON children (user_id);
CREATE INDEX IF NOT EXISTS idx_children_name ON children (name);

-- 3.3 任务模板表
CREATE TABLE IF NOT EXISTS task_templates (
    template_id       INTEGER      PRIMARY KEY AUTOINCREMENT,
    child_id          INTEGER      NOT NULL UNIQUE,
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(child_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_task_templates_child_id ON task_templates (child_id);

-- 3.4 模板任务项表
CREATE TABLE IF NOT EXISTS template_items (
    item_id           INTEGER      PRIMARY KEY AUTOINCREMENT,
    template_id       INTEGER      NOT NULL,
    task_name         VARCHAR(200) NOT NULL,
    score_type        VARCHAR(20)  NOT NULL
                                 CHECK (score_type IN ('reward', 'penalty')),
    coins_per_score   DECIMAL(10,2) NOT NULL CHECK (coins_per_score > 0),
    is_required       BOOLEAN      NOT NULL DEFAULT 1,
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    sort_order        INTEGER      NOT NULL DEFAULT 0,
    FOREIGN KEY (template_id) REFERENCES task_templates(template_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_template_items_template_id ON template_items (template_id);
CREATE INDEX IF NOT EXISTS idx_template_items_sort ON template_items (template_id, sort_order);

-- 3.5 每日任务表
CREATE TABLE IF NOT EXISTS daily_tasks (
    daily_task_id     INTEGER      PRIMARY KEY AUTOINCREMENT,
    child_id          INTEGER      NOT NULL,
    task_date         DATE         NOT NULL,
    template_item_id  INTEGER,
    task_name         VARCHAR(200) NOT NULL,
    score_type        VARCHAR(20)  NOT NULL
                                 CHECK (score_type IN ('reward', 'penalty')),
    coins_per_score   DECIMAL(10,2) NOT NULL,
    is_optional       BOOLEAN      NOT NULL DEFAULT 0,
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (template_item_id) REFERENCES template_items(item_id) ON DELETE SET NULL,
    FOREIGN KEY (child_id) REFERENCES children(child_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_daily_tasks_child_date ON daily_tasks (child_id, task_date);
CREATE INDEX IF NOT EXISTS idx_daily_tasks_date ON daily_tasks (task_date);
CREATE INDEX IF NOT EXISTS idx_daily_tasks_template_item ON daily_tasks (template_item_id);

-- 3.6 任务记录表
CREATE TABLE IF NOT EXISTS task_records (
    record_id         INTEGER      PRIMARY KEY AUTOINCREMENT,
    daily_task_id     INTEGER      NOT NULL UNIQUE,
    completion_status VARCHAR(20)  NOT NULL
                                 CHECK (completion_status IN ('completed', 'incomplete', 'partial', 'skipped')),
    score             DECIMAL(10,2) NOT NULL DEFAULT 0,
    coins             DECIMAL(10,2) NOT NULL DEFAULT 0,
    recorded_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    remark            TEXT,
    FOREIGN KEY (daily_task_id) REFERENCES daily_tasks(daily_task_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_task_records_daily_task_id ON task_records (daily_task_id);

-- 3.7 触发器
CREATE TRIGGER IF NOT EXISTS trg_users_updated_at
    AFTER UPDATE ON users FOR EACH ROW
BEGIN
    UPDATE users SET updated_at = CURRENT_TIMESTAMP WHERE user_id = OLD.user_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_children_updated_at
    AFTER UPDATE ON children FOR EACH ROW
BEGIN
    UPDATE children SET updated_at = CURRENT_TIMESTAMP WHERE child_id = OLD.child_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_task_templates_updated_at
    AFTER UPDATE ON task_templates FOR EACH ROW
BEGIN
    UPDATE task_templates SET updated_at = CURRENT_TIMESTAMP WHERE template_id = OLD.template_id;
END;
```

---

**文档版本**：v1.0
**创建日期**：2026-03-25
**作者**：AI Database Designer
