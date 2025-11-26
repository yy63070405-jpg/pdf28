# Gunicorn 配置文件

import multiprocessing
import os

# 绑定地址
bind = '0.0.0.0:5000'

# Worker 进程数
workers = 2

# Worker 类型
worker_class = 'sync'

# 超时时间（秒）
timeout = 120
keepalive = 5

# 最大请求数（防止内存泄漏）
max_requests = 1000
max_requests_jitter = 50

# 日志
chdir = '/www/wwwroot/pdf-flask'
accesslog = 'logs/access.log'
errorlog = 'logs/error.log'
loglevel = 'info'

# 进程名
proc_name = 'pdf-flask'

# Daemon
daemon = False

# PID 文件
pidfile = 'logs/gunicorn.pid'
