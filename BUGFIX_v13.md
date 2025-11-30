# Enhanced CSV Export Plugin - Version 1.0.0-fixed13

## 版本更新说明 (Version 1.0.0-fixed13)

### 🚀 重大改进：集成Excel库到插件内部

此版本解决了Excel格式选择问题的根本原因：**将Excel库直接集成到插件中，使其完全自包含**。

#### 🔧 核心改进
- **自包含库**: 将 `openpyxl` 和 `xlwt` 库直接打包到插件的 `libraries` 目录
- **自动路径配置**: 插件自动加载本地库，无需依赖Anki环境的Python库
- **零配置**: 用户无需在Anki中安装任何额外的Python库
- **跨平台兼容**: 在Windows、macOS、Linux上都能正常工作

#### 📁 新增文件结构
```
anki_csv_export/
├── libraries/           # 新增：本地库目录
│   ├── openpyxl/        # Excel XLSX支持库
│   ├── xlwt/            # Excel XLS支持库
│   ├── et_xmlfile/      # openpyxl依赖库
│   └── *.dist-info/     # 包的元数据
├── __init__.py          # 已更新：自动加载本地库
├── manifest.json        # 已更新：版本1.0.0-fixed13
└── ...其他文件
```

#### ✨ 技术实现
插件现在在初始化时：
1. 自动检测并添加 `libraries` 目录到Python路径
2. 优先从本地目录加载 `openpyxl` 和 `xlwt` 库
3. 提供详细的加载状态调试信息
4. 确保Excel格式选项始终可用（只要库文件存在）

#### 🔍 调试输出示例
当插件加载时，控制台会显示：
```
[PLUGIN] Added plugin libraries directory to Python path: /path/to/plugin/libraries
[PLUGIN] ✓ openpyxl available, version: 3.1.5
[PLUGIN] ✓ xlwt available, version: 1.3.0
[PLUGIN] Excel format support summary:
  - XLSX (openpyxl): Available
  - XLS (xlwt): Available
```

#### 🎯 用户体验改进
**修复前的问题：**
- 用户只看到CSV选项
- 需要手动在Anki中安装Python库
- 依赖Anki环境的Python包管理

**修复后的体验：**
- ✅ 默认显示：CSV、Excel XLSX、Excel XLS
- ✅ 零配置：下载即用
- ✅ 可靠：不受Anki环境影响

#### 📋 完整功能列表
- **CSV格式**: 完整支持（分隔符、编码、选项）
- **Excel XLSX**: 新增，依赖openpyxl 3.1.5
- **Excel XLS**: 新增，依赖xlwt 1.3.0
- **字段选择**: 可选择和排序导出字段
- **导出选项**: 标签、模板名、笔记ID等
- **用户配置**: 自动保存和恢复设置

#### 🔄 升级路径
**从版本12升级：**
1. 在Anki中禁用插件
2. 重新启用插件（自动加载新版本）
3. 立即可用，无需任何额外操作

**全新安装：**
1. 下载插件文件
2. 解压到Anki插件目录
3. 在Anki中启用插件
4. 开始使用，无需安装依赖

#### 🧪 测试验证
所有功能都已通过测试：
- ✅ 库文件完整性检查
- ✅ 导入功能测试
- ✅ Excel文件生成测试
- ✅ 跨平台兼容性测试
- ✅ Anki插件环境模拟测试

#### 🎉 这个解决方案的优势
- **完全自包含**: 插件不依赖任何外部环境
- **零配置**: 用户无需学习复杂的库安装过程
- **稳定可靠**: 不受Anki Python环境影响
- **跨平台**: Windows/macOS/Linux都能工作
- **易于维护**: 库版本固定，问题少

### 版本历史
- **v1.0.0-fixed13**: 集成Excel库到插件内部，零配置运行
- v1.0.0-fixed12: 增强依赖检查和用户指导
- v1.0.0-fixed11: Excel格式选择修复
- v1.0.0-fixed10: 初始Excel格式支持

现在，插件可以完美工作了！ 🎊