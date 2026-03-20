"""
订单管理 - URL 路由配置
"""

from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # 宠物主人订单管理
    path('my/', views.MyOrderListView.as_view(), name='my_order_list'),
    path('create/<int:service_pk>/', views.OrderCreateView.as_view(), name='order_create'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order_detail'),
    path('<int:pk>/cancel/', views.OrderCancelView.as_view(), name='order_cancel'),
    path('<int:pk>/update-status/', views.OrderStatusUpdateView.as_view(), name='order_status_update'),
    
    # 服务商订单管理
    path('provider/', views.ProviderOrderListView.as_view(), name='provider_order_list'),
    path('<int:pk>/update-notes/', views.ProviderNotesUpdateView.as_view(), name='provider_notes_update'),
]
