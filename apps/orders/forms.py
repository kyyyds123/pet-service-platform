"""
订单管理 - 表单定义
"""

from django import forms
from django.utils import timezone
from .models import Order, OrderStatus


class OrderCreateForm(forms.ModelForm):
    """
    创建订单表单
    宠物主人填写预约信息，服务地址从服务商资料自动获取
    """
    
    service_date = forms.DateField(
        label='服务日期',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'min': timezone.now().date().isoformat()
        })
    )
    
    service_time = forms.TimeField(
        label='服务时间',
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        })
    )
    
    pet = forms.ModelChoiceField(
        queryset=None,  # 在视图中动态设置
        label='选择宠物',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    contact_phone = forms.CharField(
        label='联系电话',
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入联系电话'
        })
    )
    
    pet_owner_notes = forms.CharField(
        label='备注（选填）',
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '如有特殊需求请在此说明...'
        })
    )
    
    class Meta:
        model = Order
        fields = ['service_date', 'service_time', 'pet', 'contact_phone', 'pet_owner_notes']
    
    def __init__(self, user, service, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.service = service
        # 动态设置宠物查询集
        from apps.pets.models import Pet
        self.fields['pet'].queryset = Pet.objects.filter(owner=user, is_active=True)
        
        # 如果用户有联系电话，设置为默认值
        if user.phone:
            self.fields['contact_phone'].initial = user.phone
    
    def clean_service_date(self):
        """验证服务日期"""
        service_date = self.cleaned_data['service_date']
        if service_date < timezone.now().date():
            raise forms.ValidationError('服务日期不能早于今天')
        return service_date
    
    def save(self, commit=True):
        """保存订单，自动从服务商资料获取地址"""
        order = super().save(commit=False)
        
        # 从服务商资料获取服务地址
        try:
            provider_profile = order.service.provider.provider_profile
            order.address = provider_profile.service_address or '地址未设置'
        except:
            order.address = '地址未设置'
        
        if commit:
            order.save()
        
        return order


class OrderStatusUpdateForm(forms.Form):
    """
    订单状态更新表单
    """
    
    status = forms.ChoiceField(
        label='新状态',
        choices=[
            (OrderStatus.CONFIRMED, '确认订单'),
            (OrderStatus.IN_PROGRESS, '开始服务'),
            (OrderStatus.COMPLETED, '完成服务'),
            (OrderStatus.CANCELLED, '取消订单'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    remarks = forms.CharField(
        label='备注',
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': '可选：添加状态变更说明...'
        })
    )


class ProviderNotesForm(forms.ModelForm):
    """
    服务商备注表单
    """
    
    provider_notes = forms.CharField(
        label='服务商备注',
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '添加内部备注...'
        })
    )
    
    class Meta:
        model = Order
        fields = ['provider_notes']
