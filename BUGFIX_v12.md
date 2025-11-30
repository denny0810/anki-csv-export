# Enhanced CSV Export Plugin - Version 1.0.0-fixed12

## 版本更新说明 (Version 1.0.0-fixed12)

### 修复内容
- **增强依赖检查**: 添加了详细的依赖库检查和错误处理
- **用户指导**: 当Excel格式不可用时，在UI中显示安装指导信息
- **调试信息**: 改进了控制台调试输出，提供更详细的依赖状态信息
- **错误处理**: 增强了对依赖库导入错误的处理

### 新增功能
- **依赖状态显示**: 在导出对话框中显示缺失的依赖库信息
- **安装指导**: 提供清晰的pip安装命令指导
- **可视化提示**: 使用黄色背景信息框提醒用户安装依赖库

### 依赖管理
#### 必需的库
- **openpyxl**: 用于Excel XLSX格式导出
- **xlwt**: 用于Excel XLS格式导出

#### 安装方法
如果在插件中看不到Excel格式选项，请按以下步骤安装依赖：

1. 打开Anki的Python控制台 (`Ctrl+Shift+;`)
2. 依次运行以下命令：
   ```python
   import pip
   pip.main(['install', 'openpyxl'])    # 安装XLSX支持
   pip.main(['install', 'xlwt'])        # 安装XLS支持
   ```
3. 重启Anki
4. 重新加载插件（禁用后重新启用）

### 调试信息
此版本会在控制台输出详细的依赖检查信息：
- ✅ openpyxl available: XLSX格式可用
- ✗ openpyxl not available: 缺少openpyxl库
- ✗ xlwt not available: 缺少xlwt库

### 用户体验改进
- 当检测到缺失依赖时，会在导出对话框顶部显示黄色信息框
- 提供具体的安装命令和步骤指导
- 保持所有现有功能（CSV、字段选择、排序等）完全不变

### 向下兼容
- 完全兼容之前版本的所有设置
- 配置文件结构无变化
- CSV格式导出功能完全保持

### 版本历史
- v1.0.0-fixed12: 增强依赖检查和用户指导
- v1.0.0-fixed11: Excel格式选择修复
- v1.0.0-fixed10: 初始Excel格式支持