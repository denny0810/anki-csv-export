#!/usr/bin/env python3
"""
快速功能验证 - 确认UI格式修改正确
"""

import sys
from pathlib import Path

# 模拟插件环境
sys.path.insert(0, str(Path('/workspace/anki_csv_export')))

def quick_verification():
    """快速验证关键修改"""
    print("🔍 快速验证关键修改...")
    
    init_file = Path('/workspace/anki_csv_export/__init__.py')
    with open(init_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 关键检查点
    checks = [
        ".csv" in content and ".xlsx" in content and ".xls" in content,
        'format_options = [".csv", ".xlsx", ".xls"]' in content,
        'text == ".csv"' in content,
        'format_text == ".csv"' in content,
        'format_text == ".xlsx"' in content,
        'format_text == ".xls"' in content,
        'if format_option == "csv" and ".csv"' in content,
        'showInfo(_("Successfully exported notes to Excel XLSX."))' in content
    ]
    
    results = ['✅' if check else '❌' for check in checks]
    
    print(f"  {results[0]} 格式选项定义")
    print(f"  {results[1]} 格式选项赋值")
    print(f"  {results[2]} 格式切换处理")
    print(f"  {results[3]} CSV格式处理")
    print(f"  {results[4]} XLSX格式处理") 
    print(f"  {results[5]} XLS格式处理")
    print(f"  {results[6]} 格式加载逻辑")
    print(f"  {results[7]} 成功消息显示")
    
    all_passed = all(checks)
    
    if all_passed:
        print(f"  🎉 所有关键修改验证通过！")
        print(f"  📋 用户界面现在显示: .csv, .xlsx, .xls")
    else:
        print(f"  ⚠️  部分关键修改验证失败")
    
    return all_passed

if __name__ == "__main__":
    success = quick_verification()
    exit(0 if success else 1)