"""
服务管理 - 表单定义
"""

from django import forms
from .models import Service, ServiceCategory, ServiceAvailability
from apps.pets.models import PetType


class ServiceForm(forms.ModelForm):
    """
    服务表单
    """
    
    name = forms.CharField(
        max_length=100,
        label='服务名称',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入服务名称'
        })
    )
    
    category = forms.ModelChoiceField(
        queryset=ServiceCategory.objects.filter(is_active=True),
        label='服务分类',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    description = forms.CharField(
        label='服务描述',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': '详细描述服务内容...'
        })
    )
    
    price = forms.DecimalField(
        label='价格（元）',
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00'
        })
    )
    
    original_price = forms.DecimalField(
        label='原价（元）',
        required=False,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '可选，用于显示折扣'
        })
    )
    
    duration = forms.IntegerField(
        label='服务时长（分钟）',
        min_value=15,
        initial=60,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '60'
        })
    )
    
    applicable_pet_types = forms.MultipleChoiceField(
        choices=PetType.choices,
        label='适用宠物类型',
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    
    image = forms.ImageField(
        label='服务图片',
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    includes = forms.CharField(
        label='服务内容',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '详细描述服务包含的具体项目...'
        })
    )
    
    requirements = forms.CharField(
        label='注意事项',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '宠物主人需要准备的物品或注意事项...'
        })
    )
    
    is_featured = forms.BooleanField(
        label='设为推荐服务',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = Service
        fields = [
            'name', 'category', 'description', 'price', 'original_price',
            'duration', 'applicable_pet_types', 'image', 'includes',
            'requirements', 'is_featured'
        ]
    
    def clean_applicable_pet_types(self):
        """将多选值转换为JSON列表"""
        return self.cleaned_data['applicable_pet_types'] or []


class ServiceAvailabilityForm(forms.ModelForm):
    """
    服务可用时间表单
    """
    
    weekday = forms.ChoiceField(
        choices=ServiceAvailability.WeekDay.choices,
        label='星期',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    start_time = forms.TimeField(
        label='开始时间',
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        })
    )
    
    end_time = forms.TimeField(
        label='结束时间',
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        })
    )
    
    max_bookings = forms.IntegerField(
        label='最大预约数',
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = ServiceAvailability
        fields = ['weekday', 'start_time', 'end_time', 'max_bookings']
    
    def clean(self):
        """验证时间逻辑"""
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        
        if start_time and end_time:
            if start_time >= end_time:
                raise forms.ValidationError('结束时间必须晚于开始时间')
        
        return cleaned_data


class ServiceSearchForm(forms.Form):
    """
    服务搜索表单
    """
    
    keyword = forms.CharField(
        label='关键词',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '搜索服务名称...'
        })
    )
    
    category = forms.ModelChoiceField(
        queryset=ServiceCategory.objects.filter(is_active=True),
        label='分类',
        required=False,
        empty_label='所有分类',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    pet_type = forms.ChoiceField(
        choices=[('', '所有类型')] + list(PetType.choices),
        label='宠物类型',
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    min_price = forms.DecimalField(
        label='最低价格',
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0'
        })
    )
    
    max_price = forms.DecimalField(
        label='最高价格',
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '不限'
        })
    )
    
    sort_by = forms.ChoiceField(
        label='排序',
        required=False,
        choices=[
            ('-created_at', '最新发布'),
            ('price', '价格从低到高'),
            ('-price', '价格从高到低'),
            ('-order_count', '最受欢迎'),
        ],
        initial='-created_at',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
