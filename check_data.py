#!/usr/bin/env python
"""检查服务数据"""
import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pet.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 先不导入django，直接读取文件确认settings内容
with open('pet/settings.py', 'r', encoding='utf-8') as f:
    content = f.read()
    if 'simpleui' in content:
        print("警告: settings.py 中仍包含 simpleui")
    else:
        print("✓ settings.py 中没有 simpleui")
