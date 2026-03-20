"""
宠物管理 - URL 路由配置
"""

from django.urls import path
from . import views

app_name = 'pets'

urlpatterns = [
    # 宠物管理
    path('', views.PetListView.as_view(), name='pet_list'),
    path('create/', views.PetCreateView.as_view(), name='pet_create'),
    path('<int:pk>/', views.PetDetailView.as_view(), name='pet_detail'),
    path('<int:pk>/edit/', views.PetUpdateView.as_view(), name='pet_update'),
    path('<int:pk>/delete/', views.PetDeleteView.as_view(), name='pet_delete'),
    
    # 健康记录
    path('<int:pet_pk>/health/', views.HealthRecordListView.as_view(), name='health_record_list'),
    path('<int:pet_pk>/health/create/', views.HealthRecordCreateView.as_view(), name='health_record_create'),
    path('<int:pet_pk>/health/<int:pk>/edit/', views.HealthRecordUpdateView.as_view(), name='health_record_update'),
    path('<int:pet_pk>/health/<int:pk>/delete/', views.HealthRecordDeleteView.as_view(), name='health_record_delete'),
    
    # 照片管理
    path('<int:pet_pk>/photos/', views.PetPhotoUploadView.as_view(), name='photo_upload'),
    path('<int:pet_pk>/photos/<int:pk>/delete/', views.PetPhotoDeleteView.as_view(), name='photo_delete'),
    
    # 档案导出
    path('<int:pk>/export/', views.PetExportView.as_view(), name='pet_export'),
]
