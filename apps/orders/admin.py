"""
订单管理 - 后台管理配置
"""

from django.contrib import admin
from .models import Order, OrderStatusHistory


class OrderStatusHistoryInline(admin.TabularInline):
    """订单状态历史内联"""
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ['old_status', 'new_status', 'changed_by', 'remarks', 'created_at']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """订单后台管理"""
    
    list_display = [
        'order_number', 'pet_owner', 'provider', 'service',
        'status', 'total_amount', 'service_date', 'created_at'
    ]
    list_filter = ['status', 'created_at', 'service_date']
    search_fields = ['order_number', 'pet_owner__username', 'provider__username']
    list_select_related = ['pet_owner', 'provider', 'service']
    date_hierarchy = 'created_at'
    inlines = [OrderStatusHistoryInline]
    
    fieldsets = (
        ('订单信息', {
            'fields': ('order_number', 'status', 'service', 'pet')
        }),
        ('参与方', {
            'fields': ('pet_owner', 'provider')
        }),
        ('服务时间', {
            'fields': ('service_date', 'service_time')
        }),
        ('价格信息', {
            'fields': ('service_price', 'additional_fee', 'discount_amount', 'total_amount')
        }),
        ('联系信息', {
            'fields': ('address', 'contact_phone')
        }),
        ('备注', {
            'fields': ('pet_owner_notes', 'provider_notes')
        }),
    )
    
    readonly_fields = ['order_number', 'total_amount']


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    """订单状态历史后台管理"""
    
    list_display = ['order', 'old_status', 'new_status', 'changed_by', 'created_at']
    list_filter = ['new_status', 'created_at']
    search_fields = ['order__order_number']
