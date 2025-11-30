# Bug Fix v7 - setAlignment Method Error

## 问题描述
在版本 1.0.0-fixed6 中，插件启动时出现 `TypeError: arguments did not match any overloaded call` 错误。

## 错误信息
```
TypeError: arguments did not match any overloaded call:
  setAlignment(self, w: Optional[QWidget], alignment: Qt.AlignmentFlag): argument 1 has unexpected type 'int'
  setAlignment(self, l: Optional[QLayout], alignment: Qt.AlignmentFlag): argument 1 has unexpected type 'int'
  setAlignment(self, a0: Qt.AlignmentFlag): argument 1 has unexpected type 'int'
```

## 根本原因
在第251行使用了错误的 `setAlignment` 调用：
```python
layout.setAlignment(1)  # Center alignment
```

在 PyQt6 中，`setAlignment` 方法不接受整数参数，需要使用 `Qt.AlignmentFlag` 枚举值。

## 修复方案
1. **添加 Qt 导入：**
   在导入语句中添加 `Qt` 模块

2. **修复 setAlignment 调用：**
   **修复前：**
   ```python
   layout.setAlignment(1)  # Center alignment
   ```
   
   **修复后：**
   ```python
   layout.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Center alignment
   ```

## 文件修改
- `anki_csv_export/__init__.py` - 添加 Qt 导入，修复 setAlignment 调用
- `anki_csv_export/manifest.json` - 更新版本到 1.0.0-fixed7

## 测试步骤
1. 重新加载插件 (取消勾选 → 重新勾选 → 重启Anki)
2. 打开浏览器，选择笔记
3. 点击 "Export Notes to CSV..."
4. 确认字段选择界面正常显示，无错误

## 版本历史
- v1.0.0-fixed1: 初始版本
- v1.0.0-fixed2: 修复翻译函数导入问题
- v1.0.0-fixed3: 修复变量作用域冲突
- v1.0.0-fixed4: 修复数据库架构不兼容 (移除 did 列)
- v1.0.0-fixed5: 添加字段选择和重排序功能
- v1.0.0-fixed6: 修复 QWidget 导入错误
- v1.0.0-fixed7: 修复 setAlignment 方法调用

## 作者
MiniMax Agent

## 日期
2025-11-07