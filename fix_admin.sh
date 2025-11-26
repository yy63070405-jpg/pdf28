#!/bin/bash
# 修复后台无法访问的问题

echo "============================================================"
echo "🔧 PDF28 后台访问修复脚本"
echo "============================================================"

# 进入项目目录
cd /www/wwwroot/pdf-flask

echo ""
echo "📁 当前目录: $(pwd)"
echo ""

# 1. 检查项目文件
echo "============================================================"
echo "1️⃣ 检查项目文件"
echo "============================================================"

if [ -f "run.py" ]; then
    echo "✅ run.py 存在"
else
    echo "❌ run.py 不存在"
fi

if [ -f "app/__init__.py" ]; then
    echo "✅ app/__init__.py 存在"
else
    echo "❌ app/__init__.py 不存在"
fi

if [ -f "app/routes/admin.py" ]; then
    echo "✅ app/routes/admin.py 存在"
else
    echo "❌ app/routes/admin.py 不存在"
fi

if [ -f "app/templates/admin/login.html" ]; then
    echo "✅ 后台登录模板存在"
else
    echo "❌ 后台登录模板不存在"
fi

# 2. 检查配置文件
echo ""
echo "============================================================"
echo "2️⃣ 检查配置文件"
echo "============================================================"

if [ -f ".env" ]; then
    echo "✅ .env 文件存在"
    echo ""
    echo "配置内容:"
    cat .env
else
    echo "⚠️ .env 文件不存在，正在创建..."
    cat > .env << 'EOF'
FLASK_ENV=production
SECRET_KEY=your-random-secret-key-$(date +%s)-$(openssl rand -hex 16)
DATABASE_URL=sqlite:///instance/pdf_converter.db
MAX_CONTENT_LENGTH=52428800
GUEST_DAILY_LIMIT=999999
VIP_DAILY_LIMIT=999999
EOF
    echo "✅ .env 文件已创建"
fi

# 3. 创建必要目录
echo ""
echo "============================================================"
echo "3️⃣ 创建必要目录"
echo "============================================================"

mkdir -p uploads output instance logs
chmod 755 uploads output instance logs

echo "✅ 目录结构:"
ls -ld uploads output instance logs

# 4. 检查数据库
echo ""
echo "============================================================"
echo "4️⃣ 初始化数据库和管理员账号"
echo "============================================================"

python3 << 'EOF'
import os
import sys
sys.path.insert(0, '/www/wwwroot/pdf-flask')

from app import create_app, db
from app.models import Admin

app = create_app('production')

with app.app_context():
    # 创建表
    db.create_all()
    print("✅ 数据库表已创建")
    
    # 创建/重置管理员
    admin = Admin.query.filter_by(username='admin').first()
    
    if admin:
        print("⚠️ 管理员已存在，重置密码...")
        admin.set_password('admin123')
        db.session.commit()
        print("✅ 密码已重置为: admin123")
    else:
        print("📝 创建管理员账号...")
        admin = Admin(username='admin', email='admin@example.com')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("✅ 管理员创建成功!")
        print("   用户名: admin")
        print("   密码: admin123")
    
    # 验证
    if admin.check_password('admin123'):
        print("✅ 密码验证成功")
    else:
        print("❌ 密码验证失败")
EOF

# 5. 检查端口占用
echo ""
echo "============================================================"
echo "5️⃣ 检查端口占用"
echo "============================================================"

if netstat -tuln | grep :5000 > /dev/null; then
    echo "✅ 端口 5000 正在使用"
    echo ""
    echo "进程信息:"
    lsof -i :5000 | grep LISTEN
else
    echo "⚠️ 端口 5000 未被占用，项目可能未启动"
fi

# 6. 检查项目进程
echo ""
echo "============================================================"
echo "6️⃣ 检查项目进程"
echo "============================================================"

if ps aux | grep "python3 run.py" | grep -v grep > /dev/null; then
    echo "✅ 项目正在运行"
    echo ""
    ps aux | grep "python3 run.py" | grep -v grep
else
    echo "❌ 项目未运行"
    echo ""
    echo "正在启动项目..."
    nohup python3 run.py > logs/app.log 2>&1 &
    sleep 2
    
    if ps aux | grep "python3 run.py" | grep -v grep > /dev/null; then
        echo "✅ 项目启动成功"
    else
        echo "❌ 项目启动失败，查看日志:"
        tail -20 logs/app.log
    fi
fi

# 7. 测试路由
echo ""
echo "============================================================"
echo "7️⃣ 测试后台路由"
echo "============================================================"

python3 << 'EOF'
import sys
sys.path.insert(0, '/www/wwwroot/pdf-flask')

from app import create_app

app = create_app('production')

print("已注册的 admin 路由:")
for rule in app.url_map.iter_rules():
    if 'admin' in str(rule):
        print(f"  {rule.methods - {'HEAD', 'OPTIONS'}} {rule}")
EOF

# 8. 测试访问
echo ""
echo "============================================================"
echo "8️⃣ 测试后台访问"
echo "============================================================"

echo "测试 HTTP 请求..."
curl -I http://127.0.0.1:5000/admin 2>&1 | head -1

echo ""
echo "============================================================"
echo "✅ 修复完成！"
echo "============================================================"
echo ""
echo "后台访问地址:"
echo "  https://2.pdf28.com/admin"
echo ""
echo "登录信息:"
echo "  用户名: admin"
echo "  密码: admin123"
echo ""
echo "如果仍然无法访问，请检查:"
echo "  1. 查看日志: tail -f logs/app.log"
echo "  2. 检查 Nginx 配置"
echo "  3. 检查防火墙设置"
echo ""
