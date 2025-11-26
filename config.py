"""
PDF Converter Flask - Configuration
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    
    # Secret Key
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'pdf28-secret-key-change-this-in-production-2024'
    
    # Database - SQLite (简单轻量,适合中小型网站)
    # 如果需要 MySQL,请安装: pip install pymysql cryptography
    # 然后取消下面 MySQL 配置的注释
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'pdf28.db')
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # MySQL 配置(需要时启用)
    # MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    # MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or ''
    # MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    # MYSQL_PORT = os.environ.get('MYSQL_PORT') or '3306'
    # MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'pdf28'
    # 
    # SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
    #     f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4'
    # 
    # SQLALCHEMY_ENGINE_OPTIONS = {
    #     'pool_size': 10,
    #     'pool_recycle': 3600,
    #     'pool_pre_ping': True,
    #     'max_overflow': 20
    # }
    
    # Upload Settings
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'xlsx', 'xls', 'png', 'jpg', 'jpeg'}
    
    # File Retention
    FILE_RETENTION_MINUTES = 30
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # Pagination
    ITEMS_PER_PAGE = 20
    
    # Guest Limits (免费无限制)
    GUEST_DAILY_LIMIT = 999999  # 无限制
    VIP_DAILY_LIMIT = 999999    # 无限制
    
    # App Settings
    APP_NAME = 'PDF Converter Online'
    APP_VERSION = '1.0.0'
    
    @staticmethod
    def init_app(app):
        """Initialize app with config"""
        # Create upload folders
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.OUTPUT_FOLDER, exist_ok=True)


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    # 域名配置 - 修复 admin 跳转问题
    # 使用反向代理时配置(推荐)
    SERVER_NAME = 'www.pdf28.com'
    
    # 如果直接访问 5000 端口(不用反向代理),改为:
    # SERVER_NAME = 'www.pdf28.com:5000'
    
    # 🔴 重要: 你有SSL证书,所以使用 https
    PREFERRED_URL_SCHEME = 'https'
    
    # 应用根路径
    APPLICATION_ROOT = '/'
    
    # 反向代理信任设置(重要!)
    # 告诉 Flask 信任来自反向代理的头部信息
    PROXY_FIX_ENABLED = True


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
