"""
宠物走失/寻回模块 - 后台管理
"""

from django.contrib import admin
from .models import LostFoundPost, LostFoundComment


@admin.register(LostFoundPost)
class LostFoundPostAdmin(admin.ModelAdmin):
    list_display = ['pet_name', 'post_type', 'location', 'status', 'author', 'created_at']
    list_filter = ['post_type', 'status', 'is_active', 'created_at']
    search_fields = ['pet_name', 'description', 'location', 'contact_phone']
    list_select_related = ['author']


@admin.register(LostFoundComment)
class LostFoundCommentAdmin(admin.ModelAdmin):
    list_display = ['post', 'author', 'has_clue', 'is_active', 'created_at']
    list_filter = ['has_clue', 'is_active', 'created_at']
