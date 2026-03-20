#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pet.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.services.models import Service

print("所有服务:")
for s in Service.objects.all():
    print(f"  - {s.name} | {s.category.name} | {s.status} | ¥{s.price}")

print("\n搜索'行为':")
results = Service.objects.filter(name__icontains='行为')
print(f"  找到 {results.count()} 个结果")
for s in results:
    print(f"    - {s.name} ({s.category.name})")
