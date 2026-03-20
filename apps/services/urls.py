"""
服务管理 - URL 路由配置
"""

from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    # 服务浏览
    path('', views.ServiceListView.as_view(), name='service_list'),
    path('<int:pk>/', views.ServiceDetailView.as_view(), name='service_detail'),
    
    # 分类浏览
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    
    # 服务商管理
    path('my/', views.MyServiceListView.as_view(), name='my_service_list'),
    path('create/', views.ServiceCreateView.as_view(), name='service_create'),
    path('<int:pk>/edit/', views.ServiceUpdateView.as_view(), name='service_update'),
    path('<int:pk>/delete/', views.ServiceDeleteView.as_view(), name='service_delete'),
    path('<int:pk>/toggle/', views.ServiceToggleStatusView.as_view(), name='service_toggle'),
    path('<int:pk>/withdraw/', views.ServiceWithdrawView.as_view(), name='service_withdraw'),
    path('<int:pk>/submit/', views.ServiceSubmitView.as_view(), name='service_submit'),
    
    # 服务时间设置
    path('availability/', views.AvailabilityListView.as_view(), name='availability_list'),
    path('availability/create/', views.AvailabilityCreateView.as_view(), name='availability_create'),
    path('availability/<int:pk>/delete/', views.AvailabilityDeleteView.as_view(), name='availability_delete'),
    
    # 服务收藏
    path('favorites/', views.MyFavoritesView.as_view(), name='my_favorites'),
    path('<int:pk>/favorite/', views.ServiceFavoriteView.as_view(), name='service_favorite'),
    
    # 管理员审核
    path('admin/review/', views.AdminServiceReviewView.as_view(), name='admin_service_review'),
    path('admin/review/<int:pk>/action/', views.AdminServiceReviewActionView.as_view(), name='admin_service_review_action'),
]
