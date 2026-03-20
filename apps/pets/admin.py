"""
宠物管理 - 后台管理配置
"""

from django.contrib import admin
from .models import Pet, PetHealthRecord, PetPhoto


class PetHealthRecordInline(admin.TabularInline):
    """健康记录内联"""
    model = PetHealthRecord
    extra = 0
    fields = ['record_type', 'title', 'record_date', 'next_due_date']


class PetPhotoInline(admin.TabularInline):
    """宠物照片内联"""
    model = PetPhoto
    extra = 0
    fields = ['image', 'caption', 'is_primary']


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    """宠物模型后台管理"""
    
    list_display = [
        'name', 'owner', 'pet_type', 'breed', 'gender',
        'get_age_display', 'is_active', 'created_at'
    ]
    list_filter = ['pet_type', 'gender', 'is_active', 'created_at']
    search_fields = ['name', 'breed', 'owner__username']
    list_select_related = ['owner']
    inlines = [PetHealthRecordInline, PetPhotoInline]
    
    fieldsets = (
        ('基本信息', {
            'fields': ('owner', 'name', 'pet_type', 'breed', 'gender')
        }),
        ('年龄信息', {
            'fields': ('birth_date', 'age_years', 'age_months')
        }),
        ('体型特征', {
            'fields': ('size', 'weight', 'color')
        }),
        ('健康信息', {
            'fields': ('is_neutered', 'medical_notes')
        }),
        ('其他信息', {
            'fields': ('personality', 'special_needs', 'photo', 'is_active')
        }),
    )


@admin.register(PetHealthRecord)
class PetHealthRecordAdmin(admin.ModelAdmin):
    """健康记录后台管理"""
    
    list_display = [
        'pet', 'record_type', 'title', 'record_date',
        'next_due_date', 'veterinarian'
    ]
    list_filter = ['record_type', 'record_date']
    search_fields = ['pet__name', 'title', 'veterinarian']
    date_hierarchy = 'record_date'


@admin.register(PetPhoto)
class PetPhotoAdmin(admin.ModelAdmin):
    """宠物照片后台管理"""
    
    list_display = ['pet', 'caption', 'is_primary', 'uploaded_at']
    list_filter = ['is_primary', 'uploaded_at']
    search_fields = ['pet__name', 'caption']
