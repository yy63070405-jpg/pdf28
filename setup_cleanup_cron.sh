#!/bin/bash
# 设置自动清理任务 - 每天凌晨3点执行

echo "🔧 设置 PDF28 文件自动清理任务..."

# 项目目录
PROJECT_DIR="/www/wwwroot/pdf-flask"

# 添加执行权限
chmod +x "$PROJECT_DIR/cleanup_files.py"

# 创建日志目录
mkdir -p "$PROJECT_DIR/logs"

# 创建 cron 任务
CRON_JOB="0 3 * * * cd $PROJECT_DIR && /usr/bin/python3 cleanup_files.py >> logs/cleanup.log 2>&1"

# 检查任务是否已存在
if crontab -l 2>/dev/null | grep -q "cleanup_files.py"; then
    echo "⚠️  清理任务已存在,更新中..."
    # 删除旧任务
    crontab -l 2>/dev/null | grep -v "cleanup_files.py" | crontab -
fi

# 添加新任务
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ 清理任务已设置!"
echo ""
echo "📋 任务详情:"
echo "  - 执行时间: 每天凌晨 3:00"
echo "  - 清理规则: 删除 3 天前的文件"
echo "  - 清理目录: uploads/ 和 output/"
echo "  - 日志文件: logs/cleanup.log"
echo ""
echo "🔍 查看当前 cron 任务:"
crontab -l | grep cleanup_files.py
echo ""
echo "📝 手动测试清理:"
echo "  cd $PROJECT_DIR && python3 cleanup_files.py"
echo ""
echo "📊 查看清理日志:"
echo "  tail -f $PROJECT_DIR/logs/cleanup.log"
