# Bug Fix v8 - Note Type Detection and Field Mapping

## 问题描述
在之前版本中，插件没有正确根据用户选择的笔记来检测对应的 note type，导致：
1. 字段选择表显示的字段名不完整或不正确
2. 导出的数据内容缺失，与选择的 note type 不匹配

## 根本原因
- 插件总是使用集合中第一个可用的 note type 来获取字段名，而不是根据用户实际选择的笔记来确定正确的 note type
- `load_field_names()` 方法没有考虑用户实际选择的笔记

## 修复方案

### 1. 添加选中笔记获取功能
**新增方法：**
- `get_selected_note_ids()` - 从浏览器中获取用户选中的笔记 ID
- `get_note_type_for_notes()` - 根据选中的笔记获取对应的 note type

### 2. 修改初始化流程
**修改前：**
```python
def __init__(self, browser: Browser):
    # ... 其他代码
    self.load_field_names()  # 使用第一个可用的 note type
```

**修改后：**
```python
def __init__(self, browser: Browser):
    # ... 其他代码
    # Get selected note IDs from browser
    self.selected_note_ids = self.get_selected_note_ids()
    self.load_field_names()  # 使用实际选择的 note type
```

### 3. 改进字段名加载逻辑
**修改前：**
```python
def load_field_names(self):
    # 直接获取第一个可用的 note type
    model = mw.col.models.first()
    # 使用该 model 的字段
```

**修改后：**
```python
def load_field_names(self):
    # 首先尝试从选中的笔记获取 note type
    model = self.get_note_type_for_notes(self.selected_note_ids)
    
    if not model:
        # 回退到第一个可用的 note type
        model = mw.col.models.first()
    
    # 使用正确的 model 获取字段信息
```

### 4. 兼容性改进
- 支持旧 API 格式（字典）和新 API 格式（对象）的 note type
- 添加了更好的错误处理和回退机制
- 确保字段顺序与 note type 定义保持一致

## 文件修改
- `anki_csv_export/__init__.py` - 添加 note type 检测逻辑
- `anki_csv_export/manifest.json` - 更新版本到 1.0.0-fixed8

## 技术细节

### 笔记 ID 获取
- 支持 Anki 25.09.2 的新 API
- 回退到旧版 API 的兼容性处理
- 卡片 ID 到笔记 ID 的正确转换

### 字段映射
- 根据实际的 note type 字段定义来映射数据
- 确保导出的字段顺序与 note type 定义一致
- 处理字段不匹配的情况（添加空字符串占位）

## 测试步骤
1. **重新加载插件**
2. **创建测试场景：**
   - 在不同 note type 中创建一些笔记
   - 在浏览器中只选择特定 note type 的笔记
3. **验证功能：**
   - 字段选择表应显示正确 note type 的字段
   - 导出的 CSV 包含完整的字段内容
   - 字段顺序与 note type 定义一致

## 预期结果
- 字段选择界面显示正确 note type 的所有字段
- 导出的 CSV 文件包含所有选中的字段内容
- 不再出现字段缺失或不匹配的问题

## 版本历史
- v1.0.0-fixed1: 初始版本
- v1.0.0-fixed2: 修复翻译函数导入问题
- v1.0.0-fixed3: 修复变量作用域冲突
- v1.0.0-fixed4: 修复数据库架构不兼容 (移除 did 列)
- v1.0.0-fixed5: 添加字段选择和重排序功能
- v1.0.0-fixed6: 修复 QWidget 导入错误
- v1.0.0-fixed7: 修复 setAlignment 方法调用
- v1.0.0-fixed8: 修复 note type 检测和字段映射问题

## 作者
MiniMax Agent

## 日期
2025-11-07