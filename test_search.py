#!/usr/bin/env python
"""测试搜索功能"""
import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pet.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from apps.services.models import Service, ServiceCategory
from django.db.models import Q

# 测试分类筛选
category = ServiceCategory.objects.filter(name='宠物医疗').first()
print(f"分类: {category.name if category else 'None'} (ID: {category.pk if category else 'None'})")

# 所有服务
all_services = Service.objects.filter(status=Service.Status.ACTIVE)
print(f"\n所有上架服务: {all_services.count()}")
for s in all_services[:5]:
    print(f"  - {s.name} ({s.category.name})")

# 按分类筛选
if category:
    filtered = all_services.filter(category=category)
    print(f"\n宠物医疗服务: {filtered.count()}")
    for s in filtered:
        print(f"  - {s.name}")

# 测试关键词搜索
print("\n搜索'行为':")
results = all_services.filter(
    Q(name__icontains='行为') | Q(description__icontains='行为')
)
print(f"  找到 {results.count()} 个结果")
for s in results:
    print(f"    - {s.name} ({s.category.name})")
