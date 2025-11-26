#!/bin/bash

# 修复pdf_service.py中的语法错误的脚本

# 备份原文件
cp /www/wwwroot/pdf-flask/app/services/pdf_service.py /www/wwwroot/pdf-flask/app/services/pdf_service.py.backup

# 使用修复后的文件覆盖原始文件
cp /www/wwwroot/pdf-flask/app/services/pdf_service_fixed.py /www/wwwroot/pdf-flask/app/services/pdf_service.py

# 检查语法
python -m py_compile /www/wwwroot/pdf-flask/app/services/pdf_service.py

if [ $? -eq 0 ]; then
    echo "✓ 语法检查通过"
    echo "✓ pdf_service.py 已修复"
else
    echo "✗ 语法检查失败"
    echo "恢复原文件..."
    cp /www/wwwroot/pdf-flask/app/services/pdf_service.py.backup /www/wwwroot/pdf-flask/app/services/pdf_service.py
fi