"""
评价系统 - 表单定义
"""

from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    """
    评价表单
    """
    
    RATING_CHOICES = [
        (5, '5星 - 非常满意'),
        (4, '4星 - 满意'),
        (3, '3星 - 一般'),
        (2, '2星 - 不满意'),
        (1, '1星 - 非常不满意'),
    ]
    
    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        label='评分',
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    
    content = forms.CharField(
        label='评价内容',
        max_length=1000,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': '请分享您的服务体验...'
        })
    )
    
    tags = forms.CharField(
        label='标签（用逗号分隔）',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '例如：服务态度好, 专业, 环境干净'
        })
    )
    
    class Meta:
        model = Review
        fields = ['rating', 'content', 'tags']
    
    def clean_tags(self):
        """处理标签"""
        tags_str = self.cleaned_data.get('tags', '')
        if tags_str:
            # 分割并清理标签
            tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
            return tags[:5]  # 最多5个标签
        return []


class ProviderReplyForm(forms.ModelForm):
    """
    商家回复表单
    """
    
    provider_reply = forms.CharField(
        label='回复内容',
        max_length=500,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '感谢评价，我们会继续努力...'
        })
    )
    
    class Meta:
        model = Review
        fields = ['provider_reply']
