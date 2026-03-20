"""
宠物走失/寻回模块 - 数据模型
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class LostFoundType(models.TextChoices):
    """发布类型"""
    LOST = 'lost', _('宠物走失')
    FOUND = 'found', _('宠物寻回')
    ADOPTION = 'adoption', _('宠物领养')


class LostFoundStatus(models.TextChoices):
    """状态"""
    ACTIVE = 'active', _('进行中')
    RESOLVED = 'resolved', _('已找到/已领养')
    CLOSED = 'closed', _('已关闭')


class LostFoundPost(models.Model):
    """
    宠物走失/寻回/领养发布模型
    """
    
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lostfound_posts',
        verbose_name=_('发布人')
    )
    
    post_type = models.CharField(
        max_length=20,
        choices=LostFoundType.choices,
        verbose_name=_('发布类型')
    )
    
    status = models.CharField(
        max_length=20,
        choices=LostFoundStatus.choices,
        default=LostFoundStatus.ACTIVE,
        verbose_name=_('状态')
    )
    
    # 宠物信息
    pet_name = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('宠物名字')
    )
    
    pet_type = models.CharField(
        max_length=50,
        verbose_name=_('宠物类型')
    )
    
    breed = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('品种')
    )
    
    gender = models.CharField(
        max_length=10,
        blank=True,
        verbose_name=_('性别')
    )
    
    age = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('年龄')
    )
    
    color = models.CharField(
        max_length=100,
        verbose_name=_('毛色/特征')
    )
    
    # 详细描述
    description = models.TextField(
        max_length=2000,
        verbose_name=_('详细描述'),
        help_text=_('宠物特征、走失经过、性格特点等')
    )
    
    # 位置信息
    location = models.CharField(
        max_length=200,
        verbose_name=_('走失/发现地点')
    )
    
    location_detail = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('详细位置描述')
    )
    
    # 时间
    event_date = models.DateField(
        verbose_name=_('发生日期')
    )
    
    event_time = models.TimeField(
        blank=True,
        null=True,
        verbose_name=_('发生时间')
    )
    
    # 联系方式
    contact_name = models.CharField(
        max_length=50,
        verbose_name=_('联系人')
    )
    
    contact_phone = models.CharField(
        max_length=20,
        verbose_name=_('联系电话')
    )
    
    contact_wechat = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('微信号')
    )
    
    # 图片
    images = models.JSONField(
        default=list,
        verbose_name=_('宠物图片')
    )
    
    # 悬赏（可选）
    reward = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('悬赏金额'),
        help_text=_('如：酬谢1000元')
    )
    
    # 统计
    view_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('浏览数')
    )
    
    # 解决信息
    resolved_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('解决时间')
    )
    
    resolved_note = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('解决备注')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否显示')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )
    
    class Meta:
        verbose_name = _('走失/寻回发布')
        verbose_name_plural = _('走失/寻回发布')
        db_table = 'lostfound_post'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"[{self.get_post_type_display()}] {self.pet_name or '未知宠物'}"
    
    def mark_as_resolved(self, note=''):
        """标记为已解决"""
        from django.utils import timezone
        self.status = LostFoundStatus.RESOLVED
        self.resolved_at = timezone.now()
        self.resolved_note = note
        self.save()


class LostFoundComment(models.Model):
    """
    走失/寻回信息评论
    用于提供线索
    """
    
    post = models.ForeignKey(
        LostFoundPost,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name=_('发布')
    )
    
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lostfound_comments',
        verbose_name=_('作者')
    )
    
    content = models.TextField(
        max_length=1000,
        verbose_name=_('内容')
    )
    
    # 是否包含线索
    has_clue = models.BooleanField(
        default=False,
        verbose_name=_('是否提供线索')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否显示')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    class Meta:
        verbose_name = _('线索评论')
        verbose_name_plural = _('线索评论')
        db_table = 'lostfound_comment'
        ordering = ['-created_at']
