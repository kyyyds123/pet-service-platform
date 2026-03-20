"""
养宠知识库模块 - 后台管理
"""

from django.contrib import admin
from .models import KnowledgeCategory, KnowledgeArticle, VaccineSchedule, HealthReminder


@admin.register(KnowledgeCategory)
class KnowledgeCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'sort_order', 'is_active', 'created_at']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'view_count', 'like_count', 'is_published', 'is_featured', 'created_at']
    list_filter = ['is_published', 'is_featured', 'category', 'created_at']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}
    list_select_related = ['category']


@admin.register(VaccineSchedule)
class VaccineScheduleAdmin(admin.ModelAdmin):
    list_display = ['pet_type', 'vaccine_name', 'first_dose_months', 'booster_interval_months', 'is_active']
    list_filter = ['pet_type', 'is_active']
    search_fields = ['vaccine_name', 'pet_type']


@admin.register(HealthReminder)
class HealthReminderAdmin(admin.ModelAdmin):
    list_display = ['pet', 'reminder_type', 'title', 'next_date', 'is_completed', 'is_active']
    list_filter = ['reminder_type', 'is_completed', 'is_active', 'next_date']
    search_fields = ['title', 'pet__name']
