"""
宠物管理 - 表单定义
"""

from django import forms
from .models import Pet, PetHealthRecord, PetPhoto, PetType, PetGender, PetSize


class PetForm(forms.ModelForm):
    """
    宠物信息表单
    """
    
    name = forms.CharField(
        max_length=50,
        label='宠物名字',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入宠物名字'
        })
    )
    
    pet_type = forms.ChoiceField(
        choices=PetType.choices,
        label='宠物类型',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    breed = forms.CharField(
        max_length=50,
        label='品种',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：金毛、布偶猫'
        })
    )
    
    gender = forms.ChoiceField(
        choices=PetGender.choices,
        label='性别',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    birth_date = forms.DateField(
        label='出生日期',
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    age_years = forms.IntegerField(
        label='年龄（年）',
        required=False,
        min_value=0,
        max_value=50,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0'
        })
    )
    
    age_months = forms.IntegerField(
        label='年龄（月）',
        required=False,
        min_value=0,
        max_value=11,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0'
        })
    )
    
    size = forms.ChoiceField(
        choices=[('', '---')] + list(PetSize.choices),
        label='体型',
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    weight = forms.DecimalField(
        label='体重（kg）',
        required=False,
        min_value=0,
        max_value=200,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：5.5'
        })
    )
    
    color = forms.CharField(
        max_length=50,
        label='毛色/颜色',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：金黄色'
        })
    )
    
    photo = forms.ImageField(
        label='宠物照片',
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    is_neutered = forms.BooleanField(
        label='已绝育',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    medical_notes = forms.CharField(
        label='医疗备注',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '过敏史、慢性疾病、用药情况等'
        })
    )
    
    personality = forms.CharField(
        label='性格特点',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': '例如：活泼好动、温顺亲人'
        })
    )
    
    special_needs = forms.CharField(
        label='特殊需求',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': '例如：需要特殊饮食、害怕陌生人'
        })
    )
    
    class Meta:
        model = Pet
        fields = [
            'name', 'pet_type', 'breed', 'gender',
            'birth_date', 'age_years', 'age_months',
            'size', 'weight', 'color', 'photo',
            'is_neutered', 'medical_notes', 'personality', 'special_needs'
        ]


class PetHealthRecordForm(forms.ModelForm):
    """
    宠物健康记录表单
    """
    
    record_type = forms.ChoiceField(
        choices=PetHealthRecord.RECORD_TYPES,
        label='记录类型',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    title = forms.CharField(
        max_length=100,
        label='标题',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：年度疫苗接种'
        })
    )
    
    description = forms.CharField(
        label='详细描述',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '详细描述情况...'
        })
    )
    
    record_date = forms.DateField(
        label='记录日期',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    next_due_date = forms.DateField(
        label='下次提醒日期',
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    veterinarian = forms.CharField(
        max_length=100,
        label='兽医/医院',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：XX宠物医院'
        })
    )
    
    cost = forms.DecimalField(
        label='费用（元）',
        required=False,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00'
        })
    )
    
    attachments = forms.FileField(
        label='附件',
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )
    
    notes = forms.CharField(
        label='备注',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2
        })
    )
    
    class Meta:
        model = PetHealthRecord
        fields = [
            'record_type', 'title', 'description',
            'record_date', 'next_due_date', 'veterinarian',
            'cost', 'attachments', 'notes'
        ]


class PetPhotoForm(forms.ModelForm):
    """
    宠物照片表单
    """
    
    image = forms.ImageField(
        label='照片',
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    caption = forms.CharField(
        max_length=200,
        label='照片说明',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '添加照片说明...'
        })
    )
    
    is_primary = forms.BooleanField(
        label='设为主图',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = PetPhoto
        fields = ['image', 'caption', 'is_primary']
