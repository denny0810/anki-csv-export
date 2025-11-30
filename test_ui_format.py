#!/usr/bin/env python3
"""
UI格式优化测试 - 验证文件扩展名格式显示
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, '/workspace/anki_csv_export')

def test_ui_format_changes():
    """测试UI格式显示修改"""
    print("="*60)
    print("🚀 ANKI CSV EXPORT PLUGIN v1.0.0-fixed15 - UI格式优化测试")
    print("="*60)
    
    # 读取插件主文件
    init_file = Path('/workspace/anki_csv_export/__init__.py')
    with open(init_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("📋 UI格式显示验证:")
    
    # 检查格式选项显示
    checks = {
        "格式选项显示为文件扩展名": 'format_options = [\".csv\", \".xlsx\", \".xls\"]' in content,
        "CSV选项检查": 'if format_text == \".csv\"' in content and 'text == _(\"CSV\")' not in content.replace('Successfully exported notes to CSV', ''),
        "XLSX选项检查": 'if format_text == \".xlsx\"' in content and 'Excel XLSX\"' not in content.replace('Successfully exported notes to Excel XLSX', ''),
        "XLS选项检查": 'if format_text == \".xls\"' in content and 'Excel XLS\"' not in content.replace('Successfully exported notes to Excel XLS', ''),
        "on_format_changed方法": 'is_csv = text == \".csv\"' in content,
        "文件过滤器更新": 'if format_text == \".csv\"' in content and 'file_filter = ' in content,
        "文件扩展名处理": 'if format_text == \".csv\" and not filename.endswith(\'.csv\')' in content,
        "成功消息显示": 'if format_text == \".csv\"' in content and 'Successfully exported notes to' in content
    }
    
    for check, result in checks.items():
        status = "✅" if result else "❌"
        print(f"  {status} {check}")
    
    # 统计修改数量
    old_patterns = content.count('"CSV"') + content.count('_("CSV")')  # 应该大大减少
    new_patterns = content.count('".csv"')  # 应该增加
    
    print(f"\n📊 修改统计:")
    print(f"  旧格式文本 'CSV' 出现次数: {old_patterns}")
    print(f"  新格式文本 '.csv' 出现次数: {new_patterns}")
    
    all_passed = all(checks.values())
    
    print(f"\n🎯 验证结果:")
    if all_passed:
        print(f"  ✅ 所有UI格式显示修改验证通过!")
        print(f"  📝 格式选项现在显示为: .csv, .xlsx, .xls")
        print(f"  🎨 界面更简洁清晰，用户体验提升")
    else:
        print(f"  ❌ 部分修改验证未通过，请检查上述问题")
    
    return all_passed

def test_functional_compatibility():
    """测试功能兼容性"""
    print(f"\n🔧 功能兼容性测试:")
    
    # 测试库加载
    try:
        import openpyxl
        from openpyxl import Workbook
        print(f"  ✅ openpyxl 加载正常")
    except Exception as e:
        print(f"  ❌ openpyxl 加载失败: {e}")
        return False
    
    try:
        import xlwt
        print(f"  ✅ xlwt 加载正常")
    except Exception as e:
        print(f"  ❌ xlwt 加载失败: {e}")
        return False
    
    # 测试Excel文件创建
    import tempfile
    try:
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            wb = Workbook()
            ws = wb.active
            ws['A1'] = "测试"
            wb.save(tmp.name)
            file_size = os.path.getsize(tmp.name)
            print(f"  ✅ XLSX文件创建测试通过 ({file_size} bytes)")
            os.unlink(tmp.name)
    except Exception as e:
        print(f"  ❌ XLSX文件创建失败: {e}")
        return False
    
    try:
        with tempfile.NamedTemporaryFile(suffix='.xls', delete=False) as tmp:
            wb = xlwt.Workbook()
            ws = wb.add_sheet("Test")
            ws.write(0, 0, "测试")
            wb.save(tmp.name)
            file_size = os.path.getsize(tmp.name)
            print(f"  ✅ XLS文件创建测试通过 ({file_size} bytes)")
            os.unlink(tmp.name)
    except Exception as e:
        print(f"  ❌ XLS文件创建失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    try:
        ui_passed = test_ui_format_changes()
        func_passed = test_functional_compatibility()
        
        print(f"\n" + "="*60)
        if ui_passed and func_passed:
            print(f"🎉 全部测试通过！插件v1.0.0-fixed15优化成功")
            print(f"✨ UI格式显示更简洁，功能完全兼容")
            print(f"📋 用户现在可以看到: .csv, .xlsx, .xls")
        else:
            print(f"⚠️  部分测试未通过，请检查修改内容")
        print(f"="*60)
        
        exit(0 if ui_passed and func_passed else 1)
        
    except Exception as e:
        print(f"❌ 测试过程出错: {e}")
        import traceback
        traceback.print_exc()
        exit(1)