#!/usr/bin/env python3
"""
自动清理脚本 - 删除3天前的转换文件
"""
import os
import time
from datetime import datetime, timedelta

# 配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output')
RETENTION_DAYS = 3  # 保留3天


def format_size(size_bytes):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def cleanup_folder(folder_path, retention_days=3):
    """清理指定文件夹中超过指定天数的文件"""
    if not os.path.exists(folder_path):
        print(f"⚠️  文件夹不存在: {folder_path}")
        return 0, 0
    
    print(f"\n📁 清理文件夹: {folder_path}")
    print(f"⏰ 删除 {retention_days} 天前的文件")
    
    deleted_files = 0
    deleted_size = 0
    current_time = time.time()
    cutoff_time = current_time - (retention_days * 24 * 60 * 60)
    
    # 遍历文件夹
    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            filepath = os.path.join(root, filename)
            
            try:
                # 获取文件修改时间
                file_mtime = os.path.getmtime(filepath)
                
                if file_mtime < cutoff_time:
                    # 获取文件大小
                    file_size = os.path.getsize(filepath)
                    
                    # 删除文件
                    os.remove(filepath)
                    
                    deleted_files += 1
                    deleted_size += file_size
                    
                    # 计算文件年龄
                    file_age_days = (current_time - file_mtime) / (24 * 60 * 60)
                    print(f"  ✅ 删除: {filename} ({format_size(file_size)}, {file_age_days:.1f}天前)")
                    
            except Exception as e:
                print(f"  ❌ 错误: {filename} - {str(e)}")
    
    return deleted_files, deleted_size


def cleanup_empty_dirs(folder_path):
    """删除空文件夹"""
    deleted_dirs = 0
    
    for root, dirs, files in os.walk(folder_path, topdown=False):
        for dirname in dirs:
            dirpath = os.path.join(root, dirname)
            try:
                if not os.listdir(dirpath):  # 如果文件夹为空
                    os.rmdir(dirpath)
                    deleted_dirs += 1
                    print(f"  🗑️  删除空文件夹: {dirname}")
            except Exception as e:
                pass
    
    return deleted_dirs


def main():
    """主函数"""
    print("=" * 60)
    print("🧹 PDF28 文件清理工具")
    print("=" * 60)
    print(f"⏰ 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    total_files = 0
    total_size = 0
    
    # 清理 uploads 文件夹
    files, size = cleanup_folder(UPLOAD_FOLDER, RETENTION_DAYS)
    total_files += files
    total_size += size
    
    # 清理 output 文件夹
    files, size = cleanup_folder(OUTPUT_FOLDER, RETENTION_DAYS)
    total_files += files
    total_size += size
    
    # 删除空文件夹
    print("\n📂 清理空文件夹...")
    deleted_dirs = cleanup_empty_dirs(UPLOAD_FOLDER)
    deleted_dirs += cleanup_empty_dirs(OUTPUT_FOLDER)
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 清理完成!")
    print(f"  🗑️  删除文件: {total_files} 个")
    print(f"  💾 释放空间: {format_size(total_size)}")
    print(f"  📁 删除空文件夹: {deleted_dirs} 个")
    print(f"⏰ 结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)


if __name__ == '__main__':
    main()
