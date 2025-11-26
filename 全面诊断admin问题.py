#!/usr/bin/env python3
"""全面诊断 admin 路由问题 - 找出根本原因"""
import sys
import os

os.chdir('/www/wwwroot/pdf-flask')
sys.path.insert(0, '/www/wwwroot/pdf-flask')

print("=" * 80)
print("全面诊断 Admin 路由问题")
print("=" * 80)

# ============================================================================
# 检查 1: 文件系统
# ============================================================================
print("\n" + "=" * 80)
print("检查 1: 文件系统")
print("=" * 80)

files_to_check = {
    'app/__init__.py': '/www/wwwroot/pdf-flask/app/__init__.py',
    'app/routes/__init__.py': '/www/wwwroot/pdf-flask/app/routes/__init__.py',
    'app/routes/admin.py': '/www/wwwroot/pdf-flask/app/routes/admin.py',
    'app/routes/main.py': '/www/wwwroot/pdf-flask/app/routes/main.py',
    'run.py': '/www/wwwroot/pdf-flask/run.py',
}

for name, path in files_to_check.items():
    exists = os.path.exists(path)
    size = os.path.getsize(path) if exists else 0
    status = "✅" if exists else "❌"
    print(f"{status} {name:30} {'存在' if exists else '不存在':10} ({size} 字节)")

# ============================================================================
# 检查 2: app/routes/__init__.py 内容
# ============================================================================
print("\n" + "=" * 80)
print("检查 2: app/routes/__init__.py 内容")
print("=" * 80)

init_path = '/www/wwwroot/pdf-flask/app/routes/__init__.py'
if os.path.exists(init_path):
    with open(init_path, 'r', encoding='utf-8') as f:
        content = f.read()
    print("文件内容:")
    print("-" * 80)
    print(content)
    print("-" * 80)
    print(f"文件大小: {len(content)} 字节")
    print(f"包含 'admin': {'✅ 是' if 'admin' in content else '❌ 否'}")
    print(f"包含 'from .': {'✅ 是' if 'from .' in content else '❌ 否'}")
else:
    print("❌ 文件不存在!")

# ============================================================================
# 检查 3: Python 导入测试
# ============================================================================
print("\n" + "=" * 80)
print("检查 3: Python 模块导入")
print("=" * 80)

import_results = {}

# 3.1 导入 app
print("\n[3.1] 导入 app 包:")
try:
    import app
    print(f"✅ 成功: {app}")
    print(f"   __file__: {app.__file__}")
    print(f"   __path__: {app.__path__}")
    import_results['app'] = True
except Exception as e:
    print(f"❌ 失败: {e}")
    import_results['app'] = False

# 3.2 导入 app.routes
print("\n[3.2] 导入 app.routes 包:")
try:
    import app.routes
    print(f"✅ 成功: {app.routes}")
    print(f"   __file__: {app.routes.__file__}")
    print(f"   __path__: {app.routes.__path__}")
    print(f"   dir(): {dir(app.routes)}")
    if hasattr(app.routes, '__all__'):
        print(f"   __all__: {app.routes.__all__}")
    import_results['app.routes'] = True
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()
    import_results['app.routes'] = False

# 3.3 直接导入 admin 模块
print("\n[3.3] 直接导入 app.routes.admin:")
try:
    import app.routes.admin as admin_module
    print(f"✅ 成功: {admin_module}")
    print(f"   __file__: {admin_module.__file__}")
    print(f"   Blueprint: {admin_module.bp}")
    print(f"   Blueprint.name: {admin_module.bp.name}")
    print(f"   Blueprint.url_prefix: {admin_module.bp.url_prefix}")
    import_results['admin_direct'] = True
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()
    import_results['admin_direct'] = False

# 3.4 从包导入 admin
print("\n[3.4] 从 app.routes 导入 admin:")
try:
    from app.routes import admin
    print(f"✅ 成功: {admin}")
    print(f"   Blueprint: {admin.bp}")
    print(f"   Blueprint.name: {admin.bp.name}")
    print(f"   Blueprint.url_prefix: {admin.bp.url_prefix}")
    import_results['admin_from'] = True
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()
    import_results['admin_from'] = False

# ============================================================================
# 检查 4: Flask 应用创建
# ============================================================================
print("\n" + "=" * 80)
print("检查 4: Flask 应用创建和蓝图注册")
print("=" * 80)

try:
    from app import create_app
    print("✅ 成功导入 create_app")
    
    flask_app = create_app('production')
    print("✅ 成功创建 Flask 应用")
    
    # 4.1 列出所有蓝图
    print("\n[4.1] 已注册的蓝图:")
    for bp_name, bp in flask_app.blueprints.items():
        print(f"  - {bp_name:15} url_prefix={bp.url_prefix}")
    
    # 4.2 检查 admin 蓝图
    if 'admin' in flask_app.blueprints:
        print("\n✅ admin 蓝图已注册")
        admin_bp = flask_app.blueprints['admin']
        print(f"   名称: {admin_bp.name}")
        print(f"   URL前缀: {admin_bp.url_prefix}")
    else:
        print("\n❌ admin 蓝图未注册!")
    
    # 4.3 列出所有路由
    print("\n[4.3] 所有注册的路由:")
    with flask_app.app_context():
        all_routes = []
        admin_routes = []
        for rule in flask_app.url_map.iter_rules():
            route_info = {
                'path': str(rule),
                'methods': ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'})),
                'endpoint': rule.endpoint
            }
            all_routes.append(route_info)
            if 'admin' in str(rule).lower() or 'admin' in rule.endpoint:
                admin_routes.append(route_info)
        
        print(f"\n总共 {len(all_routes)} 个路由")
        print(f"Admin 相关路由: {len(admin_routes)} 个")
        
        if admin_routes:
            print("\n✅ Admin 路由列表:")
            for route in admin_routes:
                print(f"  ✅ {route['path']:45} [{route['methods']:20}] -> {route['endpoint']}")
        else:
            print("\n❌ 没有找到任何 admin 路由!")
            print("\n前 20 个路由:")
            for i, route in enumerate(all_routes[:20], 1):
                print(f"  {i:2}. {route['path']:45} -> {route['endpoint']}")
    
    import_results['flask_app'] = True
    
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()
    import_results['flask_app'] = False

# ============================================================================
# 检查 5: app/__init__.py 中的蓝图注册代码
# ============================================================================
print("\n" + "=" * 80)
print("检查 5: app/__init__.py 蓝图注册代码")
print("=" * 80)

app_init_path = '/www/wwwroot/pdf-flask/app/__init__.py'
if os.path.exists(app_init_path):
    with open(app_init_path, 'r', encoding='utf-8') as f:
        app_init_content = f.read()
    
    print("查找关键代码:")
    
    # 检查导入语句
    if 'from app.routes import' in app_init_content:
        print("✅ 找到 'from app.routes import'")
        # 提取导入行
        for line in app_init_content.split('\n'):
            if 'from app.routes import' in line:
                print(f"   {line.strip()}")
    else:
        print("❌ 未找到 'from app.routes import'")
    
    # 检查蓝图注册
    if 'register_blueprint' in app_init_content:
        print("\n✅ 找到蓝图注册代码:")
        for line in app_init_content.split('\n'):
            if 'register_blueprint' in line and 'admin' in line:
                print(f"   {line.strip()}")
    else:
        print("❌ 未找到蓝图注册代码")
    
    # 检查是否有 admin
    if 'admin' in app_init_content:
        print("\n✅ 文件中包含 'admin'")
    else:
        print("\n❌ 文件中不包含 'admin'")
else:
    print("❌ app/__init__.py 不存在!")

# ============================================================================
# 总结
# ============================================================================
print("\n" + "=" * 80)
print("诊断总结")
print("=" * 80)

print("\n导入测试结果:")
for key, value in import_results.items():
    status = "✅ 通过" if value else "❌ 失败"
    print(f"  {status} {key}")

print("\n" + "=" * 80)
if all(import_results.values()):
    print("✅ 所有测试通过! admin 模块应该可以正常工作")
    print("\n如果浏览器仍然 404，请检查:")
    print("  1. Flask 应用是否正确重启")
    print("  2. 反向代理配置是否正确")
    print("  3. 访问的 URL 是否正确 (https://2.pdf28.com/admin)")
else:
    print("❌ 发现问题!")
    print("\n失败的测试:")
    for key, value in import_results.items():
        if not value:
            print(f"  ❌ {key}")
    
    print("\n建议:")
    if not import_results.get('app.routes'):
        print("  1. app/routes/__init__.py 文件有问题，需要修复")
        print("     运行: cat > /www/wwwroot/pdf-flask/app/routes/__init__.py << 'EOF'")
        print('     """Routes package"""')
        print('     from . import main, auth, convert, user, admin')
        print("     __all__ = ['main', 'auth', 'convert', 'user', 'admin']")
        print("     EOF")
    
    if not import_results.get('admin_from'):
        print("  2. 无法从 app.routes 导入 admin，检查 __init__.py 的 __all__ 定义")
    
    if not import_results.get('flask_app'):
        print("  3. Flask 应用创建失败，检查 app/__init__.py")

print("=" * 80)
