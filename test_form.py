#!/usr/bin/env python
"""测试表单"""
import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pet.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from apps.services.forms import ServiceSearchForm
from apps.services.models import ServiceCategory

# 获取宠物医疗分类
cat = ServiceCategory.objects.filter(name='宠物医疗').first()
print(f"分类: {cat.name if cat else 'None'} (ID: {cat.pk if cat else 'None'})")

# 模拟 GET 请求数据
get_data = {'category': str(cat.pk) if cat else ''}
print(f"\nGET数据: {get_data}")

# 创建表单
form = ServiceSearchForm(get_data)
print(f"表单是否有效: {form.is_valid()}")

if not form.is_valid():
    print(f"表单错误: {form.errors}")
else:
    print(f"清理后的数据: {form.cleaned_data}")
    print(f"分类值: {form.cleaned_data.get('category')}")
    print(f"分类类型: {type(form.cleaned_data.get('category'))}")
