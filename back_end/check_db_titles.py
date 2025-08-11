#!/usr/bin/env python3
"""
检查数据库中活动的标题格式
"""
import sqlite3
import os

# 获取数据库文件路径
db_path = os.path.join(os.path.dirname(__file__), 'db.sqlite3')

print(f"📊 检查数据库中的活动标题...")

# 连接到SQLite数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 获取前10个活动的标题
cursor.execute("SELECT id, title FROM activities_activity ORDER BY id LIMIT 10;")
activities = cursor.fetchall()

print(f"\n📋 数据库中前10个活动的标题:")
for id, title in activities:
    print(f"   {id}: {title}")

# 关闭数据库连接
conn.close()