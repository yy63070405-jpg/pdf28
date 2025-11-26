#!/usr/bin/env python3
"""调试导入问题"""
import sys
import os

sys.path.insert(0, '/www/wwwroot/pdf-flask')

print("=" * 60)
print("调试模块导入")
print("=" * 60)

# 1. 检查文件存在
print("\n[1] 检查文件是否存在:")
files = [
    '/www/wwwroot/pdf-flask/app/__init__.py',
    '/www/wwwroot/pdf-flask/app/routes/__init__.py',
    '/www/wwwroot/pdf-flask/app/routes/admin.py',
]
for f in files:
    exists = "✅" if os.path.exists(f) else "❌"
    print(f"  {exists} {f}")

# 2. 读取 __init__.py
print("\n[2] app/routes/__init__.py 内容:")
try:
    with open('/www/wwwroot/pdf-flask/app/routes/__init__.py', 'r') as f:
        content = f.read()
        print(content)
except Exception as e:
    print(f"❌ 读取失败: {e}")

# 3. 测试导入
print("\n[3] 测试逐步导入:")
try:
    print("  导入 app...")
    import app
    print(f"  ✅ app: {app}")
    
    print("  导入 app.routes...")
    import app.routes
    print(f"  ✅ app.routes: {app.routes}")
    
    print("  导入 app.routes.admin...")
    import app.routes.admin
    print(f"  ✅ app.routes.admin: {app.routes.admin}")
    
    print("  从 app.routes 导入 admin...")
    from app.routes import admin
    print(f"  ✅ admin: {admin}")
    print(f"  ✅ admin.bp: {admin.bp}")
    print(f"  ✅ admin.bp.name: {admin.bp.name}")
    print(f"  ✅ admin.bp.url_prefix: {admin.bp.url_prefix}")
    
except Exception as e:
    print(f"  ❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 4. 测试创建应用
print("\n[4] 测试创建应用:")
try:
    from app import create_app
    flask_app = create_app('production')
    print(f"  ✅ Flask app: {flask_app}")
    
    print("\n  已注册的蓝图:")
    for bp_name, bp in flask_app.blueprints.items():
        print(f"    - {bp_name}: {bp.url_prefix}")
    
    print("\n  Admin 路由:")
    with flask_app.app_context():
        for rule in flask_app.url_map.iter_rules():
            if 'admin' in str(rule):
                methods = ','.join(rule.methods - {'HEAD', 'OPTIONS'})
                print(f"    ✅ {str(rule):<40} [{methods}]")
    
except Exception as e:
    print(f"  ❌ 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ 所有测试通过!")
print("=" * 60)
