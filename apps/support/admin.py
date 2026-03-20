"""
智能客服与FAQ模块 - 后台管理
"""

from django.contrib import admin
from .models import FAQCategory, FAQ, ChatSession, ChatMessage, QuickReply


@admin.register(FAQCategory)
class FAQCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'sort_order', 'is_active']
    search_fields = ['name']


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'view_count', 'helpful_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'category', 'created_at']
    search_fields = ['question', 'answer']
    list_select_related = ['category']


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'user', 'status', 'is_transferred', 'created_at']
    list_filter = ['status', 'is_transferred', 'created_at']
    search_fields = ['session_id', 'user__username']


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['session', 'message_type', 'content', 'is_read', 'created_at']
    list_filter = ['message_type', 'is_read', 'created_at']


@admin.register(QuickReply)
class QuickReplyAdmin(admin.ModelAdmin):
    list_display = ['title', 'sort_order', 'is_active']
    search_fields = ['title', 'content']
