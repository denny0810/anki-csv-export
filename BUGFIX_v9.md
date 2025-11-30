# Bug Fix v9 - Remove Deck Name and Clean Config

## 问题描述
在版本 1.0.0-fixed8 中存在以下问题：
1. 由于 Anki 25.09.2 数据库架构变化，无法获取 deck name，但界面仍显示此选项
2. config.json 中包含许多无用的配置项，与实际功能不匹配
3. 界面选项与实际导出逻辑不匹配

## 改进内容

### 1. 移除 Deck Name 相关信息
**原因：** 在 Anki 25.09.2 中，deck 信息不再存储在 notes 表中，无法获取

**修改内容：**
- 移除 `include_deck_name` 默认配置
- 移除界面上的 "Include deck name column" 复选框
- 移除 `load_settings()` 中的 deck name 加载逻辑
- 移除 `save_settings()` 中的 deck name 保存逻辑
- 移除 `prepare_notes_data()` 中的 deck name 处理代码
- 移除 `write_csv()` 中的 deck name 头部处理
- 移除 CSV 输出中的 deck name 列

**代码修改示例：**
```python
# 移除前：
self.include_deck_name = QCheckBox(_("Include deck name column"))

# 移除后：
# 界面更简洁，无 deck name 选项
```

### 2. 界面选项优化
**当前可用的导出选项：**
- ✅ Include column headers
- ✅ Include tags column
- ✅ Include template name column
- ✅ Include note ID column
- ✅ CSV separator (Comma/Tab/Semicolon/Custom)

**已移除：**
- ❌ Include deck name column (无法获取数据)

### 3. Config 清理
**优化前 (冗余配置)：**
```json
{
  "csv_separator": ",",
  "include_header": true,
  "include_tags": true,
  "include_deck_name": false,
  "include_template_name": true,
  "include_note_id": false,
  "include_field_names_in_header": true,
  "encoding": "utf-8",
  "add_bom": false,
  "escape_quotes": true,
  "line_terminator": "\n",
  "field_selection": "all",
  "custom_fields": [],
  "last_export_path": "",
  "excel_compatibility": false,
  "html_stripping": false,
  "media_handling": "text_only",
  "template_specific_export": false
}
```

**优化后 (仅保留实际使用的配置)：**
```json
{
  "csv_separator": ",",
  "include_header": true,
  "include_tags": true,
  "include_template_name": true,
  "include_note_id": false,
  "encoding": "utf-8",
  "last_export_path": ""
}
```

### 4. 实际使用的配置项说明
| 配置项 | 用途 | 在代码中位置 |
|-------|------|------------|
| `csv_separator` | CSV 分隔符选择 | `write_csv()`, `load_settings()` |
| `include_header` | 是否包含 CSV 头部 | `write_csv()` |
| `include_tags` | 是否包含标签列 | `prepare_notes_data()` |
| `include_template_name` | 是否包含模板名列 | `prepare_notes_data()`, `write_csv()` |
| `include_note_id` | 是否包含笔记ID列 | `prepare_notes_data()`, `write_csv()` |
| `encoding` | 文件编码 | `write_csv()` |
| `last_export_path` | 记住上次导出路径 | `browse_file()` |

### 5. 移除的冗余配置项
- `include_deck_name` - 已废弃，无法获取数据
- `include_field_names_in_header` - 与 `include_header` 功能重复
- `add_bom` - 已在代码中硬编码处理
- `escape_quotes` - 已在 CSV 写入中处理
- `line_terminator` - 已在代码中处理
- `field_selection` - 新功能已实现，无效
- `custom_fields` - 新功能已实现，无效
- `excel_compatibility` - 未实现功能
- `html_stripping` - 未实现功能
- `media_handling` - 未实现功能
- `template_specific_export` - 未实现功能

## 优化效果
1. **界面更简洁：** 移除无法使用的选项，减少用户困惑
2. **配置更清晰：** 只保留实际使用的配置项
3. **代码更清晰：** 移除无用的变量和逻辑
4. **功能更稳定：** 专注于能正常工作的功能

## 文件修改
- `anki_csv_export/__init__.py` - 移除 deck name 相关代码
- `anki_csv_export/config.json` - 清理冗余配置项
- `anki_csv_export/manifest.json` - 更新版本到 1.0.0-fixed9

## 测试建议
1. **重新加载插件**
2. **验证界面选项：**
   - 检查 "Include deck name column" 选项已消失
   - 确认其他选项正常显示和工作
3. **测试导出功能：**
   - 确认导出的 CSV 不包含 deck name 列
   - 确认其他功能（标签、模板名、笔记ID）正常
4. **验证配置持久化：**
   - 设置选项并关闭对话框
   - 重新打开确认设置已保存

## 版本历史
- v1.0.0-fixed1: 初始版本
- v1.0.0-fixed2: 修复翻译函数导入问题
- v1.0.0-fixed3: 修复变量作用域冲突
- v1.0.0-fixed4: 修复数据库架构不兼容 (移除 did 列)
- v1.0.0-fixed5: 添加字段选择和重排序功能
- v1.0.0-fixed6: 修复 QWidget 导入错误
- v1.0.0-fixed7: 修复 setAlignment 方法调用
- v1.0.0-fixed8: 修复 note type 检测和字段映射问题
- v1.0.0-fixed9: 移除 deck name 选项，清理 config

## 作者
MiniMax Agent

## 日期
2025-11-07