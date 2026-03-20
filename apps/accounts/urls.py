"""
用户认证与账户管理 - URL 路由配置
"""

from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # 认证相关
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('password/reset/', views.PasswordResetView.as_view(), name='password_reset'),
    
    # 用户资料
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/edit/', views.ProfileEditView.as_view(), name='profile_edit'),
    path('password/change/', views.PasswordChangeView.as_view(), name='password_change'),
    
    # 服务商浏览
    path('providers/', views.ProviderListView.as_view(), name='provider_list'),
    path('providers/<int:pk>/', views.ProviderDetailView.as_view(), name='provider_detail'),
    
    # 服务商申请
    path('provider/application/', views.ProviderApplicationView.as_view(), name='provider_application'),
    path('provider/application/status/', views.ProviderApplicationStatusView.as_view(), name='application_status'),
    path('provider/application/resubmit/<int:pk>/', views.ProviderApplicationResubmitView.as_view(), name='application_resubmit'),
    
    # 管理员审核
    path('admin/provider/review/', views.AdminProviderReviewListView.as_view(), name='admin_provider_review'),
    path('admin/provider/review/<int:pk>/', views.AdminProviderReviewDetailView.as_view(), name='admin_provider_review_detail'),
]
