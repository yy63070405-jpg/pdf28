"""
初始化管理员账号
"""
import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models import Admin

print("=" * 60)
print("🔧 初始化管理员账号")
print("=" * 60)

app = create_app('production')

with app.app_context():
    try:
        # 创建所有数据库表
        db.create_all()
        print("✅ 数据库表创建成功")
        
        # 检查管理员是否存在
        admin = Admin.query.filter_by(username='admin').first()
        
        if admin:
            print("\n⚠️ 管理员账号已存在")
            print(f"   用户名: {admin.username}")
            print(f"   邮箱: {admin.email}")
            print(f"   创建时间: {admin.created_at}")
            
            # 重置密码
            print("\n🔄 正在重置密码...")
            admin.set_password('admin123')
            db.session.commit()
            print("✅ 密码已重置为: admin123")
            
        else:
            # 创建新管理员
            print("\n📝 正在创建管理员账号...")
            admin = Admin(
                username='admin',
                email='admin@example.com'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            
            print("✅ 管理员账号创建成功!")
            print(f"   用户名: admin")
            print(f"   邮箱: admin@example.com")
            print(f"   密码: admin123")
        
        # 测试密码验证
        print("\n🔍 测试密码验证...")
        if admin.check_password('admin123'):
            print("✅ 密码验证成功")
        else:
            print("❌ 密码验证失败")
        
        # 显示所有管理员
        print("\n" + "=" * 60)
        print("📋 所有管理员账号:")
        print("=" * 60)
        
        all_admins = Admin.query.all()
        for idx, a in enumerate(all_admins, 1):
            print(f"\n{idx}. 用户名: {a.username}")
            print(f"   邮箱: {a.email}")
            print(f"   创建时间: {a.created_at}")
            print(f"   最后登录: {a.last_login or '从未登录'}")
        
        print("\n" + "=" * 60)
        print("🎉 初始化完成！")
        print("=" * 60)
        print("\n后台访问地址:")
        print("   本地: http://127.0.0.1:5000/admin")
        print("   服务器: https://2.pdf28.com/admin")
        print("\n登录信息:")
        print("   用户名: admin")
        print("   密码: admin123")
        print("\n⚠️ 重要提示: 登录后请立即修改密码！")
        print()
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
