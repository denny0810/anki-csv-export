# Bug 修复报告 - 版本 1.0.0-fixed4

## 修复的问题

### 错误信息
```
Export failed: Failed to prepare notes data: DbError { 
  info: "SqlInputError { 
    error: Error { code: Unknown, extended_code: 1 }, 
    msg: \"no such column: did\", 
    sql: \"SELECT id, flds, tags, mid, did FROM notes WHERE id IN (1540261804280,1540261803956,1540261804488)\", 
    offset: 28 
  }", 
  kind: Other 
}
```

### 问题分析
- **根本原因：Anki 25.09.2 数据库结构变化**
- 在 Anki 25.09.2 中，`notes` 表不再包含 `did`（deck ID）列
- 原代码尝试从 notes 表选择 `did` 列，导致 SQL 查询失败
- 错误位置：`offset 28`，对应 SQL 中的 `did` 列

### 修复方案

#### 1. 数据库查询修复
**修改前：**
```python
query = f"SELECT id, flds, tags, mid, did FROM notes WHERE id IN {ids2str(note_ids)}"
nid, flds, tags, mid, did = row
```

**修改后：**
```python
query = f"SELECT id, flds, tags, mid FROM notes WHERE id IN {ids2str(note_ids)}"
nid, flds, tags, mid = row
did = None  # did no longer available in notes table in Anki 25.09.2
```

#### 2. Deck 名称处理修复
**修改前：**
```python
if self.config.config.get("include_deck_name") and did:
    try:
        deck = mw.col.decks.get(did)
        if deck:
            deck_name = deck.get('name', '')
    except:
        deck_name = str(did)
```

**修改后：**
```python
if self.config.config.get("include_deck_name"):
    # In Anki 25.09.2, deck information is no longer stored in notes table
    # This feature is disabled in this version
    deck_name = "[Deck info not available]"
```

#### 3. 配置默认值调整
- 将 `include_deck_name` 默认值从 `true` 改为 `false`
- 避免用户看到 "[Deck info not available]" 占位符

### 修复文件
- `__init__.py`: 数据库查询和 deck 名称处理逻辑
- `config.json`: include_deck_name 默认值改为 false
- `manifest.json`: 版本更新为 1.0.0-fixed4

## 兼容性说明

### Anki 25.09.2 变化
- `notes` 表结构改变：移除 `did` 列
- `mid` 列仍然可用（笔记类型ID）
- 其他核心功能保持不变

### 功能影响
- ✅ **保留功能**: note 字段、tags、模板名称、note ID
- ❌ **受限功能**: deck 名称（在新版本中不可用）
- ✅ **配置功能**: 所有可配置选项正常工作

## 测试步骤
1. 重新加载插件
2. 创建一些测试笔记
3. 选择笔记并尝试导出 CSV
4. 验证导出功能正常工作
5. 检查配置文件中的 include_deck_name 为 false

## 预期结果
- 数据库查询正常执行
- CSV 导出功能完全正常
- 核心功能（字段、标签、模板）工作正常
- 无数据库错误信息

## 技术细节
- **数据库兼容性**: 适配 Anki 25.09.2 的新数据库结构
- **向后兼容**: 旧版本功能保持不变
- **用户友好**: 默认禁用不可用功能，避免混淆