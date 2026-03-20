"""
仪表盘/首页 - 数据模型
此应用主要使用其他应用的模型，这里可以放置首页相关的配置模型
"""

from django.db import models
from django.utils.translation import gettext_lazy as _


class Banner(models.Model):
    """
    首页轮播图模型
    """
    
    title = models.CharField(
        max_length=100,
        verbose_name=_('标题')
    )
    
    subtitle = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('副标题')
    )
    
    image = models.ImageField(
        upload_to='banners/%Y/%m/',
        verbose_name=_('图片')
    )
    
    link = models.URLField(
        blank=True,
        verbose_name=_('链接')
    )
    
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    class Meta:
        verbose_name = _('轮播图')
        verbose_name_plural = _('轮播图')
        db_table = 'dashboard_banner'
        ordering = ['sort_order', '-created_at']
    
    def __str__(self):
        return self.title


class SiteConfig(models.Model):
    """
    站点配置模型
    """
    
    site_name = models.CharField(
        max_length=50,
        default='社区宠物服务平台',
        verbose_name=_('站点名称')
    )
    
    site_slogan = models.CharField(
        max_length=200,
        default='让宠物生活更美好',
        verbose_name=_('站点标语')
    )
    
    contact_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_('联系电话')
    )
    
    contact_email = models.EmailField(
        blank=True,
        verbose_name=_('联系邮箱')
    )
    
    footer_info = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name=_('页脚信息')
    )
    
    class Meta:
        verbose_name = _('站点配置')
        verbose_name_plural = _('站点配置')
        db_table = 'dashboard_site_config'
    
    def __str__(self):
        return self.site_name
    
    @classmethod
    def get_config(cls):
        """获取站点配置，如果不存在则创建默认配置"""
        config, created = cls.objects.get_or_create(pk=1)
        return config
