"""
评价系统 - 后台管理配置
"""

from django.contrib import admin
from .models import Review, ReviewHelpful


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """评价后台管理"""
    
    list_display = [
        'order', 'pet_owner', 'provider', 'service',
        'rating', 'helpful_count', 'is_visible', 'created_at'
    ]
    list_filter = ['rating', 'is_visible', 'created_at']
    search_fields = ['content', 'pet_owner__username', 'provider__username']
    list_select_related = ['pet_owner', 'provider', 'service', 'order']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('order', 'pet_owner', 'provider', 'service')
        }),
        ('评价内容', {
            'fields': ('rating', 'content', 'tags', 'images')
        }),
        ('商家回复', {
            'fields': ('provider_reply', 'replied_at')
        }),
        ('统计与状态', {
            'fields': ('helpful_count', 'is_visible')
        }),
    )
    
    readonly_fields = ['helpful_count', 'replied_at']


@admin.register(ReviewHelpful)
class ReviewHelpfulAdmin(admin.ModelAdmin):
    """评价有用记录后台管理"""
    
    list_display = ['review', 'user', 'created_at']
    list_filter = ['created_at']
