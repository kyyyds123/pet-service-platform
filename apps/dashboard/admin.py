"""
仪表盘/首页 - 后台管理配置
"""

from django.contrib import admin
from .models import Banner, SiteConfig


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    """轮播图后台管理"""
    
    list_display = ['title', 'sort_order', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['title', 'subtitle']
    ordering = ['sort_order', '-created_at']


@admin.register(SiteConfig)
class SiteConfigAdmin(admin.ModelAdmin):
    """站点配置后台管理"""
    
    list_display = ['site_name', 'contact_phone', 'contact_email']
    
    def has_add_permission(self, request):
        """限制只能有一个站点配置"""
        if self.model.objects.exists():
            return False
        return True
