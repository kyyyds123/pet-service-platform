"""
评价系统 - 数据模型
"""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _


class Review(models.Model):
    """
    评价模型
    宠物主人对完成的服务订单进行评价
    """
    
    # 关联信息
    order = models.OneToOneField(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='review',
        verbose_name=_('订单')
    )
    
    pet_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_given',
        verbose_name=_('评价人')
    )
    
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_received',
        verbose_name=_('被评价人')
    )
    
    service = models.ForeignKey(
        'services.Service',
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name=_('服务项目')
    )
    
    # 评分
    rating = models.SmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('评分')
    )
    
    # 评价内容
    content = models.TextField(
        max_length=1000,
        verbose_name=_('评价内容')
    )
    
    # 标签
    tags = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('评价标签'),
        help_text=_('例如：["服务态度好", "专业"]')
    )
    
    # 图片
    images = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('评价图片'),
        help_text=_('图片URL列表')
    )
    
    # 有用数
    helpful_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('有用数')
    )
    
    # 回复
    provider_reply = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('商家回复')
    )
    
    replied_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('回复时间')
    )
    
    # 状态
    is_visible = models.BooleanField(
        default=True,
        verbose_name=_('是否显示')
    )
    
    # 时间戳
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )
    
    class Meta:
        verbose_name = _('评价')
        verbose_name_plural = _('评价')
        db_table = 'reviews_review'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.pet_owner.username} 对 {self.provider.username} 的评价"
    
    def get_rating_stars(self):
        """获取星级显示"""
        return range(self.rating)
    
    def get_empty_stars(self):
        """获取空星级显示"""
        return range(5 - self.rating)
    
    def save(self, *args, **kwargs):
        """保存时更新服务商评分"""
        super().save(*args, **kwargs)
        # 更新服务商评分
        if hasattr(self.provider, 'provider_profile'):
            self.provider.provider_profile.update_rating()


class ReviewHelpful(models.Model):
    """
    评价有用记录
    记录用户认为哪些评价有用
    """
    
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='helpful_records',
        verbose_name=_('评价')
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name=_('用户')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    class Meta:
        verbose_name = _('评价有用记录')
        verbose_name_plural = _('评价有用记录')
        db_table = 'reviews_helpful'
        unique_together = ['review', 'user']
    
    def __str__(self):
        return f"{self.user.username} 认为评价有用"
