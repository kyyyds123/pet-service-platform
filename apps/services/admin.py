"""
服务管理 - 后台管理配置
"""

from django.contrib import admin
from django.utils import timezone
from .models import (
    ServiceCategory, Service, ServicePackage, ServiceAvailability,
    ServiceFavorite, ServiceReviewHistory
)


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    """服务分类后台管理"""
    
    list_display = ['name', 'slug', 'is_active', 'sort_order', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['sort_order', 'name']


class ServiceReviewHistoryInline(admin.TabularInline):
    """服务审核历史内联"""
    model = ServiceReviewHistory
    extra = 0
    readonly_fields = ['action', 'performed_by', 'note', 'created_at']
    can_delete = False


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    """服务项目后台管理"""
    
    list_display = [
        'name', 'provider', 'category', 'price',
        'status', 'is_featured', 'order_count', 'created_at'
    ]
    list_filter = ['status', 'is_featured', 'category', 'created_at']
    search_fields = ['name', 'description', 'provider__username']
    list_select_related = ['provider', 'category']
    prepopulated_fields = {'slug': ('name',)}
    actions = ['approve_services', 'reject_services']
    inlines = [ServiceReviewHistoryInline]
    
    fieldsets = (
        ('基本信息', {
            'fields': ('provider', 'category', 'name', 'slug', 'description')
        }),
        ('价格与时长', {
            'fields': ('price', 'original_price', 'duration')
        }),
        ('服务详情', {
            'fields': ('applicable_pet_types', 'image', 'includes', 'requirements')
        }),
        ('审核信息', {
            'fields': ('status', 'review_note', 'reviewed_by', 'reviewed_at'),
            'classes': ('collapse',)
        }),
        ('状态与统计', {
            'fields': ('is_featured', 'view_count', 'order_count')
        }),
    )
    
    readonly_fields = ['view_count', 'order_count', 'reviewed_at']
    
    def approve_services(self, request, queryset):
        """批量通过审核"""
        for service in queryset:
            service.status = Service.Status.ACTIVE
            service.reviewed_by = request.user
            service.reviewed_at = timezone.now()
            service.save()
            
            # 创建审核历史
            ServiceReviewHistory.objects.create(
                service=service,
                action=ServiceReviewHistory.Action.APPROVE,
                performed_by=request.user,
                note='批量审核通过'
            )
        self.message_user(request, f'已通过 {queryset.count()} 个服务的审核')
    approve_services.short_description = '批量通过审核'
    
    def reject_services(self, request, queryset):
        """批量拒绝审核"""
        for service in queryset:
            service.status = Service.Status.REJECTED
            service.reviewed_by = request.user
            service.reviewed_at = timezone.now()
            service.save()
            
            ServiceReviewHistory.objects.create(
                service=service,
                action=ServiceReviewHistory.Action.REJECT,
                performed_by=request.user,
                note='批量审核拒绝'
            )
        self.message_user(request, f'已拒绝 {queryset.count()} 个服务的审核')
    reject_services.short_description = '批量拒绝审核'


@admin.register(ServicePackage)
class ServicePackageAdmin(admin.ModelAdmin):
    """服务套餐后台管理"""
    
    list_display = ['name', 'provider', 'price', 'original_price', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    filter_horizontal = ['services']


@admin.register(ServiceAvailability)
class ServiceAvailabilityAdmin(admin.ModelAdmin):
    """服务时间后台管理"""
    
    list_display = ['provider', 'service', 'weekday', 'start_time', 'end_time', 'is_available']
    list_filter = ['weekday', 'is_available']
    search_fields = ['provider__username']
    ordering = ['weekday', 'start_time']


@admin.register(ServiceFavorite)
class ServiceFavoriteAdmin(admin.ModelAdmin):
    """服务收藏后台管理"""
    
    list_display = ['user', 'service', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'service__name']
    list_select_related = ['user', 'service']


@admin.register(ServiceReviewHistory)
class ServiceReviewHistoryAdmin(admin.ModelAdmin):
    """服务审核历史后台管理"""
    
    list_display = ['service', 'action', 'performed_by', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['service__name', 'note']
    readonly_fields = ['service', 'action', 'performed_by', 'note', 'created_at']
