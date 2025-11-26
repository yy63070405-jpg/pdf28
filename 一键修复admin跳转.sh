#!/bin/bash
# 一键修复 /admin 跳转到 127.0.0.1 的问题

echo "========================================================"
echo "一键修复 admin 跳转问题"
echo "========================================================"
echo ""

cd /www/wwwroot/pdf-flask || exit 1

echo "🔧 步骤 1: 备份配置文件..."
echo "--------------------------------------------------------"
cp config.py config.py.backup.$(date +%Y%m%d_%H%M%S)
echo "✓ 已备份到 config.py.backup.$(date +%Y%m%d_%H%M%S)"
echo ""

echo "🔧 步骤 2: 修复 config.py..."
echo "--------------------------------------------------------"

# 检查并修复 config.py
if grep -q "^[[:space:]]*SERVER_NAME[[:space:]]*=" config.py; then
    echo "找到 SERVER_NAME 配置，正在注释..."
    
    # 注释掉 SERVER_NAME
    sed -i 's/^[[:space:]]*SERVER_NAME[[:space:]]*=/#&/' config.py
    
    echo "✓ 已注释 SERVER_NAME"
else
    echo "✓ 没有找到需要注释的 SERVER_NAME"
fi

# 确保有 PREFERRED_URL_SCHEME
if ! grep -q "PREFERRED_URL_SCHEME" config.py; then
    echo "添加 PREFERRED_URL_SCHEME 配置..."
    
    # 在 ProductionConfig 类中添加配置
    sed -i '/class ProductionConfig/a\    PREFERRED_URL_SCHEME = '"'"'http'"'"'\n    APPLICATION_ROOT = '"'"'/'"'"'' config.py
    
    echo "✓ 已添加 PREFERRED_URL_SCHEME 和 APPLICATION_ROOT"
else
    echo "✓ PREFERRED_URL_SCHEME 配置已存在"
fi

echo ""
echo "修改后的 ProductionConfig:"
echo "----------------------------------------"
grep -A 10 "class ProductionConfig" config.py
echo ""

echo "🔧 步骤 3: 检查 ProxyFix 中间件..."
echo "--------------------------------------------------------"
if grep -q "ProxyFix" app/__init__.py; then
    echo "✓ ProxyFix 中间件已配置"
else
    echo "⚠️  警告: 未找到 ProxyFix 中间件"
    echo ""
    echo "需要手动添加到 app/__init__.py:"
    cat << 'EOF'
from werkzeug.middleware.proxy_fix import ProxyFix

def create_app(config_name='default'):
    app = Flask(__name__)
    # ... 其他配置 ...
    
    # 添加这段
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_for=1,
        x_proto=1,
        x_host=1,
        x_prefix=1
    )
    
    return app
EOF
fi

echo ""
echo "🔧 步骤 4: 检查 Nginx 配置..."
echo "--------------------------------------------------------"
NGINX_CONF="/www/server/panel/vhost/nginx/www.pdf28.com.conf"

if [ -f "$NGINX_CONF" ]; then
    if grep -q "proxy_set_header Host" "$NGINX_CONF"; then
        echo "✓ Nginx Host 头配置存在"
    else
        echo "⚠️  警告: Nginx 缺少 Host 头配置"
        echo ""
        echo "需要在 Nginx 配置中添加:"
        echo "proxy_set_header Host \$host;"
        echo "proxy_set_header X-Forwarded-Proto \$scheme;"
        echo ""
        echo "是否自动修复 Nginx 配置? (y/n)"
        read -r answer
        
        if [ "$answer" = "y" ]; then
            # 备份 Nginx 配置
            cp "$NGINX_CONF" "${NGINX_CONF}.backup.$(date +%Y%m%d_%H%M%S)"
            
            # 在 proxy_pass 后添加头部
            sed -i '/proxy_pass.*5000/a\        proxy_set_header Host $host;\n        proxy_set_header X-Real-IP $remote_addr;\n        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n        proxy_set_header X-Forwarded-Proto $scheme;' "$NGINX_CONF"
            
            echo "✓ Nginx 配置已更新"
            echo ""
            echo "测试 Nginx 配置..."
            if nginx -t 2>&1 | grep -q "successful"; then
                echo "✓ Nginx 配置测试通过"
                echo ""
                echo "重启 Nginx..."
                nginx -s reload
                echo "✓ Nginx 已重启"
            else
                echo "❌ Nginx 配置测试失败，已恢复备份"
                cp "${NGINX_CONF}.backup.$(date +%Y%m%d_%H%M%S)" "$NGINX_CONF"
            fi
        fi
    fi
else
    echo "⚠️  未找到 Nginx 配置文件: $NGINX_CONF"
fi

echo ""
echo "🔧 步骤 5: 重启 Gunicorn..."
echo "--------------------------------------------------------"

# 停止现有进程
if pgrep -f "gunicorn.*pdf-flask" > /dev/null; then
    echo "停止现有 Gunicorn 进程..."
    pkill -f gunicorn
    sleep 2
    echo "✓ 已停止"
fi

# 启动 Gunicorn
echo "启动 Gunicorn..."
cd /www/wwwroot/pdf-flask

if [ -f "gunicorn_config.py" ]; then
    nohup gunicorn -c gunicorn_config.py run:app > logs/gunicorn.log 2>&1 &
else
    nohup gunicorn -w 2 -b 0.0.0.0:5000 --timeout 120 run:app > logs/gunicorn.log 2>&1 &
fi

sleep 3

if pgrep -f "gunicorn.*pdf-flask" > /dev/null; then
    echo "✓ Gunicorn 启动成功"
    ps aux | grep "[g]unicorn.*pdf-flask"
else
    echo "❌ Gunicorn 启动失败"
    echo ""
    echo "查看错误日志:"
    tail -20 logs/gunicorn.log
    exit 1
fi

echo ""
echo "🧪 步骤 6: 测试修复结果..."
echo "--------------------------------------------------------"

sleep 2

echo "测试 1: 本地访问"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:5000/admin 2>/dev/null)
echo "  HTTP 状态码: $RESPONSE"

if [ "$RESPONSE" = "302" ] || [ "$RESPONSE" = "301" ]; then
    LOCATION=$(curl -s -I http://127.0.0.1:5000/admin 2>/dev/null | grep -i "Location:" | tr -d '\r')
    echo "  重定向位置: $LOCATION"
fi

echo ""
echo "测试 2: 域名访问"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://www.pdf28.com/admin 2>/dev/null)
echo "  HTTP 状态码: $RESPONSE"

if [ "$RESPONSE" = "302" ] || [ "$RESPONSE" = "301" ]; then
    LOCATION=$(curl -s -I http://www.pdf28.com/admin 2>/dev/null | grep -i "Location:" | tr -d '\r')
    echo "  重定向位置: $LOCATION"
    
    if echo "$LOCATION" | grep -q "127.0.0.1"; then
        echo "  ❌ 仍然重定向到 127.0.0.1"
        echo ""
        echo "  可能需要:"
        echo "  1. 清除浏览器缓存"
        echo "  2. 检查是否还有其他配置问题"
        echo "  3. 查看日志: tail -50 logs/gunicorn.log"
    else
        echo "  ✓ 重定向正常！"
    fi
fi

echo ""
echo "测试 3: 带 Host 头测试"
LOCATION=$(curl -s -I -H "Host: www.pdf28.com" http://127.0.0.1:5000/admin 2>/dev/null | grep -i "Location:" | tr -d '\r')
if [ -n "$LOCATION" ]; then
    echo "  重定向位置: $LOCATION"
    
    if echo "$LOCATION" | grep -q "www.pdf28.com"; then
        echo "  ✓ Flask 正确识别了 Host 头"
    else
        echo "  ❌ Flask 未正确识别 Host 头"
    fi
fi

echo ""
echo "========================================================"
echo "修复完成"
echo "========================================================"
echo ""
echo "✅ 已完成的操作:"
echo "  1. 注释了 config.py 中的 SERVER_NAME"
echo "  2. 添加了 PREFERRED_URL_SCHEME 配置"
echo "  3. 检查了 ProxyFix 中间件"
echo "  4. 检查了 Nginx 配置"
echo "  5. 重启了 Gunicorn 服务"
echo "  6. 测试了修复结果"
echo ""
echo "📋 后续步骤:"
echo "  1. 清除浏览器缓存"
echo "  2. 访问 http://www.pdf28.com/admin"
echo "  3. 检查是否还跳转到 127.0.0.1"
echo ""
echo "📝 查看日志:"
echo "  tail -f /www/wwwroot/pdf-flask/logs/gunicorn.log"
echo ""
echo "🔄 如需回滚:"
echo "  cp config.py.backup.* config.py"
echo "  pkill -f gunicorn && gunicorn -c gunicorn_config.py run:app &"
echo ""
