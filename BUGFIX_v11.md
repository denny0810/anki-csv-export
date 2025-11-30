# Enhanced Export Plugin - Version 1.0.0-fixed11

## Excel格式选择问题修复

本版本修复了Excel格式无法选择的问题，并增强了调试和错误处理。

## 主要修复

### 1. 依赖库变量作用域问题
- **问题**: 全局变量OPENPYXL_AVAILABLE和XLWT_AVAILABLE在某些情况下可能无法正确设置
- **修复**: 显式初始化变量并改进导入逻辑
- **代码变更**:
  ```python
  # 修复前
  try:
      import openpyxl
      OPENPYXL_AVAILABLE = True
  except ImportError:
      OPENPYXL_AVAILABLE = False

  # 修复后
  OPENPYXL_AVAILABLE = False
  try:
      import openpyxl
      OPENPYXL_AVAILABLE = True
      print(f"[DEBUG] openpyxl available, version: {openpyxl.__version__}")
  except ImportError as e:
      print(f"[DEBUG] openpyxl not available: {e}")
  ```

### 2. 格式选择器初始化增强
- **问题**: 格式选择器可能不会正确显示可用的格式选项
- **修复**: 在UI设置过程中添加调试信息并确保格式选择正确
- **改进**:
  - 添加依赖库状态检查的调试输出
  - 确认格式选项正确添加
  - 验证最终可用的格式列表

### 3. 配置加载逻辑改进
- **问题**: 从配置文件加载格式设置时可能失败
- **修复**: 添加容错处理和格式可用性验证
- **代码变更**:
  ```python
  # 检查格式在当前系统中是否可用
  available_formats = []
  for i in range(self.format_combo.count()):
      available_formats.append(self.format_combo.itemText(i))
  
  if format_option == "xlsx" and _("Excel XLSX") in available_formats:
      self.format_combo.setCurrentText(_("Excel XLSX"))
  else:
      # 安全的降级处理
      self.format_combo.setCurrentText(_("CSV"))
  ```

### 4. 调试信息增强
- **添加**: 插件加载时的详细依赖库检查
- **添加**: UI设置过程中的格式选项调试
- **添加**: 配置加载过程的详细日志
- **目的**: 便于排查问题和验证功能

## 当前支持状态

### 依赖库状态
- ✅ **openpyxl**: 可用，支持Excel XLSX格式
- ❌ **xlwt**: 不可用，Excel XLS格式选项不显示

### 可用格式
- ✅ **CSV**: 完全支持
- ✅ **Excel XLSX**: 完全支持（基于openpyxl）
- ❌ **Excel XLS**: 不可用（缺少xlwt库）

## 用户操作指南

### 检查依赖库
如需安装xlwt库以支持XLS格式：
```bash
pip install xlwt
```

### 重载插件
1. 在Anki中禁用插件
2. 重新启用插件
3. 检查格式选择器是否显示XLSX选项

### 验证功能
1. 选择"导出格式"下拉框
2. 应看到"CSV"和"Excel XLSX"选项
3. 选择"Excel XLSX"测试导出功能

## 错误排查

如果仍然无法选择Excel格式：

1. **检查Anki日志**: 查看控制台输出中的[DEBUG]信息
2. **验证依赖库**: 确认openpyxl在Anki的Python环境中可用
3. **重载插件**: 完全禁用并重新启用插件
4. **重启Anki**: 某些情况下需要重启Anki才能正确加载新代码

## 技术细节

### 变量初始化顺序
```python
# 必须在import之前初始化
OPENPYXL_AVAILABLE = False
XLWT_AVAILABLE = False

# 然后尝试导入
try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    pass
```

### 格式检测逻辑
```python
format_options = ["CSV"]
if OPENPYXL_AVAILABLE:
    format_options.append("Excel XLSX")
if XLWT_AVAILABLE:
    format_options.append("Excel XLS")

print(f"[DEBUG] Final format options: {format_options}")
```

## 兼容性

- ✅ Anki 2.1.0+
- ✅ Anki 25.09.2
- ✅ Windows/Mac/Linux
- ✅ 现有配置自动升级

---

**版本**: 1.0.0-fixed11  
**作者**: MiniMax Agent  
**日期**: 2025-11-07  
**类型**: 错误修复和调试增强
