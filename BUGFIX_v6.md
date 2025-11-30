# Bug Fix v6 - QWidget Import Error

## 问题描述
在版本 1.0.0-fixed5 中，插件启动时出现 `NameError: name 'QWidget' is not defined` 错误。

## 错误信息
```
Traceback (most recent call last):
  File "...\anki_csv_export\__init__.py", line 248, in setup_field_table
    container = QWidget()
                ^^^^^^^^
NameError: name 'QWidget' is not defined
```

## 根本原因
在 `setup_field_table()` 方法中使用了 `QWidget` 类，但该类没有在导入语句中包含。

## 修复方案
在导入语句中添加 `QWidget` ：

**修复前：**
```python
from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QCheckBox, 
    QComboBox, QLabel, QGroupBox, QGridLayout, QFileDialog,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QSpinBox, QFrame, QApplication, QAction
)
```

**修复后：**
```python
from aqt.qt import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QCheckBox, 
    QComboBox, QLabel, QGroupBox, QGridLayout, QFileDialog,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QSpinBox, QFrame, QApplication, QAction, QWidget
)
```

## 文件修改
- `anki_csv_export/__init__.py` - 添加 QWidget 导入
- `anki_csv_export/manifest.json` - 更新版本到 1.0.0-fixed6

## 测试步骤
1. 重新加载插件 (取消勾选 → 重新勾选 → 重启Anki)
2. 打开浏览器，选择笔记
3. 点击 "Export Notes to CSV..."
4. 确认字段选择界面正常显示，无导入错误

## 版本历史
- v1.0.0-fixed1: 初始版本
- v1.0.0-fixed2: 修复翻译函数导入问题
- v1.0.0-fixed3: 修复变量作用域冲突
- v1.0.0-fixed4: 修复数据库架构不兼容 (移除 did 列)
- v1.0.0-fixed5: 添加字段选择和重排序功能
- v1.0.0-fixed6: 修复 QWidget 导入错误

## 作者
MiniMax Agent

## 日期
2025-11-07