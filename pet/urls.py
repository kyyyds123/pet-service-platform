"""
社区宠物服务平台 - 主 URL 路由配置
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # 管理后台
    path("admin/", admin.site.urls),
    
    # 应用路由
    path("", include("apps.dashboard.urls")),           # 首页/仪表盘
    path("accounts/", include("apps.accounts.urls")),   # 用户认证
    path("pets/", include("apps.pets.urls")),           # 宠物管理
    path("services/", include("apps.services.urls")),   # 服务管理
    path("orders/", include("apps.orders.urls")),       # 订单管理
    path("reviews/", include("apps.reviews.urls")),     # 评价系统
]

# 开发环境静态文件和媒体文件服务
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
