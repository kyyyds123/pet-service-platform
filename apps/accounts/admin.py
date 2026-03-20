"""
用户认证与账户管理 - 后台管理配置
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, ProviderProfile, PetOwnerProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """用户模型后台管理配置"""
    
    list_display = [
        'username', 'email', 'phone', 'role', 
        'is_verified', 'is_active', 'date_joined'
    ]
    list_filter = ['role', 'is_verified', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'phone', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        (_('额外信息'), {
            'fields': ('role', 'phone', 'avatar', 'address', 'bio', 'is_verified')
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (_('角色信息'), {
            'fields': ('role',)
        }),
    )


@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    """服务商资料后台管理配置"""
    
    list_display = [
        'company_name', 'user', 'rating', 'review_count',
        'completed_orders', 'is_approved', 'created_at'
    ]
    list_filter = ['is_approved', 'rating', 'created_at']
    search_fields = ['company_name', 'user__username', 'business_license']
    filter_horizontal = ['service_types']
    ordering = ['-rating', '-completed_orders']
    
    fieldsets = (
        (_('基本信息'), {
            'fields': ('user', 'company_name', 'business_license')
        }),
        (_('服务信息'), {
            'fields': ('service_types', 'business_hours', 'service_area')
        }),
        (_('统计数据'), {
            'fields': ('rating', 'review_count', 'total_orders', 'completed_orders')
        }),
        (_('审核状态'), {
            'fields': ('is_approved', 'approved_at')
        }),
    )
    
    readonly_fields = ['rating', 'review_count', 'total_orders', 'completed_orders', 'approved_at']


@admin.register(PetOwnerProfile)
class PetOwnerProfileAdmin(admin.ModelAdmin):
    """宠物主人资料后台管理配置"""
    
    list_display = ['user', 'pet_count', 'total_orders', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__email']
    filter_horizontal = ['preferred_service_types']
    ordering = ['-created_at']
    
    readonly_fields = ['pet_count', 'total_orders']
