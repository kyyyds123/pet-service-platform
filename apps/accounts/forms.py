"""
用户认证 - 表单定义
"""

from django import forms
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError

from .models import User, ProviderProfile, PetOwnerProfile, ProviderApplication


class UserLoginForm(forms.Form):
    """
    用户登录表单
    """
    
    username = forms.CharField(
        label='用户名',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入用户名'
        })
    )
    
    password = forms.CharField(
        label='密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入密码'
        })
    )
    
    remember_me = forms.BooleanField(
        label='记住我',
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    def clean(self):
        """验证用户名和密码"""
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise ValidationError('用户名或密码不正确')
            if not user.is_active:
                raise ValidationError('该账号已被禁用')
            self.user = user
        
        return cleaned_data
    
    def get_user(self):
        """获取验证通过的用户"""
        return getattr(self, 'user', None)


class UserRegistrationForm(forms.ModelForm):
    """
    用户注册表单
    """
    
    ROLE_CHOICES = [
        ('pet_owner', '宠物主人'),
        ('provider', '服务商'),
    ]
    
    role = forms.ChoiceField(
        label='注册身份',
        choices=ROLE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    
    password1 = forms.CharField(
        label='密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入密码（至少8位）'
        }),
        min_length=8
    )
    
    password2 = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请再次输入密码'
        })
    )
    
    phone = forms.CharField(
        label='手机号码',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '选填，用于接收订单通知'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'role']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入用户名'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入邮箱地址'
            }),
        }
    
    def clean_username(self):
        """验证用户名是否已存在"""
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError('该用户名已被注册')
        return username
    
    def clean_email(self):
        """验证邮箱是否已存在"""
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise ValidationError('该邮箱已被注册')
        return email
    
    def clean(self):
        """验证两次密码是否一致"""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise ValidationError('两次输入的密码不一致')
        
        return cleaned_data
    
    def save(self, commit=True):
        """创建用户"""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.role = self.cleaned_data['role']
        
        if commit:
            user.save()
        
        return user


class UserProfileForm(forms.ModelForm):
    """
    用户资料编辑表单
    """
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'avatar', 'bio']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '名'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '姓'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': '邮箱地址'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '手机号码'
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '个人简介'
            }),
        }


class ProviderProfileForm(forms.ModelForm):
    """
    服务商资料编辑表单
    """
    
    company_name = forms.CharField(
        max_length=100,
        label='公司名称',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入公司或店铺名称'
        })
    )
    
    business_license = forms.CharField(
        max_length=50,
        label='营业执照号',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '选填'
        })
    )
    
    business_hours = forms.CharField(
        max_length=100,
        label='营业时间',
        initial='09:00-18:00',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：09:00-18:00'
        })
    )
    
    service_area = forms.CharField(
        max_length=200,
        label='服务区域',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：北京市朝阳区'
        })
    )
    
    service_address = forms.CharField(
        max_length=200,
        label='服务地址',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入门店地址或服务地点'
        })
    )
    
    class Meta:
        model = ProviderProfile
        fields = ['company_name', 'business_license', 'business_hours', 'service_area', 'service_address']


class PetOwnerProfileForm(forms.ModelForm):
    """
    宠物主人资料编辑表单
    """
    
    class Meta:
        model = PetOwnerProfile
        fields = ['preferred_service_types']
        widgets = {
            'preferred_service_types': forms.CheckboxSelectMultiple
        }
        labels = {
            'preferred_service_types': '偏好服务类型'
        }


class UserPasswordChangeForm(forms.Form):
    """
    用户密码修改表单
    """
    
    old_password = forms.CharField(
        label='当前密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入当前密码'
        })
    )
    
    new_password1 = forms.CharField(
        label='新密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入新密码（至少8位）'
        }),
        min_length=8
    )
    
    new_password2 = forms.CharField(
        label='确认新密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请再次输入新密码'
        })
    )
    
    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
    
    def clean_old_password(self):
        """验证旧密码"""
        old_password = self.cleaned_data.get('old_password')
        if not self.user.check_password(old_password):
            raise forms.ValidationError('当前密码不正确')
        return old_password
    
    def clean(self):
        """验证两次新密码是否一致"""
        cleaned_data = super().clean()
        new_password1 = cleaned_data.get('new_password1')
        new_password2 = cleaned_data.get('new_password2')
        
        if new_password1 and new_password2:
            if new_password1 != new_password2:
                raise forms.ValidationError('两次输入的新密码不一致')
        return cleaned_data
    
    def save(self, commit=True):
        """保存新密码"""
        self.user.set_password(self.cleaned_data['new_password1'])
        if commit:
            self.user.save()
        return self.user


class PasswordResetForm(forms.Form):
    """
    忘记密码表单
    输入用户名即可重置密码
    """
    
    username = forms.CharField(
        label='用户名',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入您的用户名'
        })
    )
    
    new_password1 = forms.CharField(
        label='新密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入新密码（至少8位）'
        }),
        min_length=8
    )
    
    new_password2 = forms.CharField(
        label='确认新密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请再次输入新密码'
        })
    )
    
    def clean_username(self):
        """验证用户名是否存在"""
        username = self.cleaned_data.get('username')
        try:
            self.user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise forms.ValidationError('该用户名不存在')
        return username
    
    def clean(self):
        """验证两次新密码是否一致"""
        cleaned_data = super().clean()
        new_password1 = cleaned_data.get('new_password1')
        new_password2 = cleaned_data.get('new_password2')
        
        if new_password1 and new_password2:
            if new_password1 != new_password2:
                raise forms.ValidationError('两次输入的新密码不一致')
        return cleaned_data
    
    def save(self, commit=True):
        """保存新密码"""
        user = self.user
        user.set_password(self.cleaned_data['new_password1'])
        if commit:
            user.save()
        return user


class ProviderApplicationForm(forms.ModelForm):
    """
    服务商申请表单
    用户申请成为服务商时填写
    """
    
    company_name = forms.CharField(
        label='公司/店铺名称',
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入公司或店铺名称'
        })
    )
    
    business_license = forms.CharField(
        label='营业执照号',
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '选填'
        })
    )
    
    business_license_image = forms.ImageField(
        label='营业执照图片',
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control'
        })
    )
    
    contact_name = forms.CharField(
        label='联系人姓名',
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入联系人姓名'
        })
    )
    
    contact_phone = forms.CharField(
        label='联系人电话',
        max_length=11,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入联系人电话'
        })
    )
    
    contact_email = forms.EmailField(
        label='联系人邮箱',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入联系人邮箱'
        })
    )
    
    service_types = forms.ModelMultipleChoiceField(
        label='服务类型',
        queryset=None,  # 需要在__init__中设置
        required=False,
        widget=forms.CheckboxSelectMultiple
    )
    
    service_description = forms.CharField(
        label='服务描述',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': '请详细描述您提供的服务内容'
        })
    )
    
    service_address = forms.CharField(
        label='服务地址',
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入门店地址或服务地点'
        })
    )
    
    service_area = forms.CharField(
        label='服务区域',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：北京市朝阳区'
        })
    )
    
    business_hours = forms.CharField(
        label='营业时间',
        max_length=100,
        initial='09:00-18:00',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：09:00-18:00'
        })
    )
    
    id_card_front = forms.ImageField(
        label='身份证正面',
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control'
        })
    )
    
    id_card_back = forms.ImageField(
        label='身份证反面',
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control'
        })
    )
    
    class Meta:
        model = ProviderApplication
        fields = [
            'company_name', 'business_license', 'business_license_image',
            'contact_name', 'contact_phone', 'contact_email',
            'service_types', 'service_description', 'service_address', 
            'service_area', 'business_hours',
            'id_card_front', 'id_card_back'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 动态设置服务类型查询集
        from apps.services.models import ServiceCategory
        self.fields['service_types'].queryset = ServiceCategory.objects.all()
    
    def clean_contact_phone(self):
        """验证手机号格式"""
        phone = self.cleaned_data.get('contact_phone')
        import re
        if not re.match(r'^1[3-9]\d{9}$', phone):
            raise forms.ValidationError('请输入有效的手机号码')
        return phone


class ProviderApplicationReviewForm(forms.Form):
    """
    服务商申请审核表单
    管理员审核时使用
    """
    
    ACTION_CHOICES = [
        ('approve', '通过'),
        ('reject', '驳回'),
    ]
    
    action = forms.ChoiceField(
        label='审核结果',
        choices=ACTION_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    
    review_note = forms.CharField(
        label='审核备注',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '请输入审核备注，驳回时必须填写具体原因'
        })
    )
    
    def clean(self):
        """验证：驳回时必须填写原因"""
        cleaned_data = super().clean()
        action = cleaned_data.get('action')
        review_note = cleaned_data.get('review_note')
        
        if action == 'reject' and not review_note:
            raise forms.ValidationError('驳回申请时必须填写具体原因')
        
        return cleaned_data
