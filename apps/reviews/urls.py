"""
评价系统 - URL 路由配置
"""

from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    # 评价浏览
    path('provider/<int:provider_pk>/', views.ReviewListView.as_view(), name='review_list'),
    path('<int:pk>/', views.ReviewDetailView.as_view(), name='review_detail'),
    
    # 评价管理
    path('create/<int:order_pk>/', views.ReviewCreateView.as_view(), name='review_create'),
    path('<int:pk>/reply/', views.ProviderReplyView.as_view(), name='provider_reply'),
    path('<int:pk>/helpful/', views.ReviewHelpfulView.as_view(), name='review_helpful'),
    
    # 我的评价
    path('my/', views.MyReviewsView.as_view(), name='my_reviews'),
    path('received/', views.ProviderReviewsView.as_view(), name='provider_reviews'),
]
