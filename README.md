# Enhanced CSV Export Plugin for Anki 25.09.2

## 概述

这是一个为Anki 25.09.2设计的增强型CSV导出插件，提供灵活的导出选项和自定义配置功能。

## 主要功能

### 🚀 核心特性
- **自定义CSV分隔符**: 支持逗号、制表符、分号和自定义分隔符
- **智能字段选择**: 可选择导出所有字段或自定义字段
- **元数据包含**: 可选包含标签、牌组名、模板名、笔记ID
- **编码选项**: 支持UTF-8、UTF-8 with BOM、ASCII编码
- **配置持久化**: 自动保存用户设置，下次使用无需重新配置

### 📊 导出选项
- **字段选择**: 在导出前选择要包含的特定字段
- **列标题**: 可选包含CSV列标题行
- **字符处理**: 自动处理Anki特殊字符（\x1f → tab, \x1e → newline）
- **引号转义**: 智能处理包含分隔符或引号的字段

### 🛠️ 用户界面
- **现代化对话框**: 基于PyQt6的直观用户界面
- **实时预览**: 字段选择界面实时显示可用的字段
- **文件浏览**: 集成的文件选择对话框
- **多语言支持**: 完整的国际化支持

## 安装说明

### 方法1: 手动安装
1. 将插件文件夹复制到Anki的插件目录
2. 重启Anki
3. 在插件列表中启用"Enhanced CSV Export"

### 方法2: 通过Anki插件管理器
1. 打开Anki
2. 进入 Tools → Add-ons
3. 选择插件目录
4. 复制插件文件夹
5. 重新启动Anki

## 使用方法

### 通过浏览器菜单导出
1. 打开Anki浏览器（Browse）
2. 选择要导出的笔记（按Ctrl+A选择全部）
3. 右键点击或使用工具栏
4. 选择"Export Notes to CSV..."
5. 配置导出选项
6. 点击导出

### 通过主菜单导出
1. 在主界面或任何界面选择笔记
2. 进入 File → Export Notes to CSV (Enhanced)...
3. 配置导出选项
4. 点击导出

## 配置选项详解

### CSV设置
- **分隔符**: 选择CSV字段分隔符
  - 逗号 (,): 标准CSV格式
  - 制表符 (\\t): TSV格式
  - 分号 (;): 欧洲标准格式
  - 自定义: 输入任意字符作为分隔符

- **编码**: 选择文件编码方式
  - UTF-8: 标准Unicode编码
  - UTF-8 with BOM: 适合Excel的编码
  - ASCII: 纯ASCII字符

### 包含选项
- **列标题**: 在CSV第一行显示列名
- **标签列**: 包含笔记标签
- **牌组名列**: 包含笔记所属的牌组名称
- **模板名列**: 包含笔记的模板类型
- **笔记ID列**: 包含内部笔记ID（调试用）

### 字段选择
- **导出所有字段**: 按默认顺序导出所有字段
- **选择自定义字段**: 手动选择要包含的字段

## CSV输出格式

### 标准输出示例
```csv
Field 1,Field 2,Field 3,Tags,Deck Name
问题,答案1,答案2,biology,生物学
```

### 包含元数据的输出示例
```csv
Note ID,Field 1,Field 2,Field 3,Deck Name,Template Name,Tags
123456,问题,答案1,答案2,生物学,Basic,biology
```

## 配置文件

插件使用 `config.json` 文件保存设置：

```json
{
  "csv_separator": ",",
  "include_header": true,
  "include_tags": true,
  "include_deck_name": true,
  "include_template_name": true,
  "include_note_id": false,
  "encoding": "utf-8",
  "field_selection": "all",
  "custom_fields": [],
  "last_export_path": ""
}
```

### 配置文件位置
- Windows: `%APPDATA%/Anki2/addons/1234567890/config.json`
- macOS: `~/Library/Application Support/Anki2/addons/1234567890/config.json`
- Linux: `~/.local/share/Anki2/addons/1234567890/config.json`

## 故障排除

### 常见问题

**问题**: 导出时出现编码错误
**解决**: 尝试使用"UTF-8 with BOM"编码

**问题**: Excel中显示乱码
**解决**: 使用"UTF-8 with BOM"编码，或在Excel中手动选择UTF-8编码

**问题**: 自定义分隔符不工作
**解决**: 确保自定义分隔符是单个字符

**问题**: 字段选择对话框为空
**解决**: 确保您的牌组中有笔记和字段

### 调试模式
如果遇到问题，查看Anki的日志输出。插件会在控制台输出详细的调试信息。

## 兼容性

### 支持的Anki版本
- Anki 2.1.x 及以上版本
- Python 3.6+ / PyQt 5/6
- 跨平台支持 (Windows, macOS, Linux)

### 已测试环境
- Anki 25.09.2 (Python 3.13.5, Qt 6.9.1)
- Windows 10/11
- macOS 12+
- Ubuntu 20.04+

## 技术细节

### 架构设计
- **模块化设计**: 分离配置、界面和核心逻辑
- **现代API**: 使用Anki 2.1+的现代化接口
- **类型提示**: 完整的Python类型注解
- **错误处理**: 健壮的错误处理机制

### 依赖项
- Anki 2.1+ (包含所有必需组件)
- PyQt5/PyQt6 (通过Anki提供)

## 更新日志

### v1.0.0
- 初始发布
- 完整的CSV导出功能
- 自定义分隔符支持
- 字段选择界面
- 配置持久化
- 现代化用户界面

## 开发信息

### 插件ID
`1234567890` (请在manifest.json中更新为您自己的ID)

### 作者
MiniMax Agent

### 许可证
MIT License

## 贡献

欢迎提交问题报告和功能建议！请确保：
1. 提供详细的错误描述
2. 包含Anki版本信息
3. 提供复现步骤
4. 附加相关日志

## 支持

如果您需要帮助或有建议，请：
1. 查阅本文档的故障排除部分
2. 检查Anki的日志输出
3. 在Anki社区中搜索相关讨论

---

感谢使用Enhanced CSV Export Plugin！