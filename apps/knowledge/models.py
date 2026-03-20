"""
养宠知识库模块 - 数据模型
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class KnowledgeCategory(models.Model):
    """
    知识分类模型
    """
    
    name = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('分类名称')
    )
    
    slug = models.SlugField(
        max_length=50,
        unique=True,
        verbose_name=_('URL标识')
    )
    
    description = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('分类描述')
    )
    
    icon = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('图标')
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
        verbose_name = _('知识分类')
        verbose_name_plural = _('知识分类')
        db_table = 'knowledge_category'
        ordering = ['sort_order', 'name']
    
    def __str__(self):
        return self.name


class KnowledgeArticle(models.Model):
    """
    知识文章模型
    """
    
    category = models.ForeignKey(
        KnowledgeCategory,
        on_delete=models.CASCADE,
        related_name='articles',
        verbose_name=_('分类')
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('标题')
    )
    
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name=_('URL标识')
    )
    
    summary = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('摘要')
    )
    
    content = models.TextField(
        verbose_name=_('内容')
    )
    
    cover_image = models.ImageField(
        upload_to='knowledge/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('封面图')
    )
    
    # 标签
    tags = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('标签')
    )
    
    # 适用宠物类型
    applicable_pet_types = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('适用宠物类型')
    )
    
    # 统计
    view_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('浏览数')
    )
    
    like_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('点赞数')
    )
    
    # 状态
    is_published = models.BooleanField(
        default=True,
        verbose_name=_('是否发布')
    )
    
    is_featured = models.BooleanField(
        default=False,
        verbose_name=_('是否推荐')
    )
    
    # 作者
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('作者')
    )
    
    published_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('发布时间')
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
        verbose_name = _('知识文章')
        verbose_name_plural = _('知识文章')
        db_table = 'knowledge_article'
        ordering = ['-is_featured', '-published_at', '-created_at']
    
    def __str__(self):
        return self.title
    
    def increment_view(self):
        """增加浏览数"""
        self.view_count += 1
        self.save(update_fields=['view_count'])


class VaccineSchedule(models.Model):
    """
    疫苗接种计划模板
    用于生成提醒
    """
    
    pet_type = models.CharField(
        max_length=50,
        verbose_name=_('宠物类型')
    )
    
    vaccine_name = models.CharField(
        max_length=100,
        verbose_name=_('疫苗名称')
    )
    
    description = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('说明')
    )
    
    # 首次接种时间（月）
    first_dose_months = models.PositiveSmallIntegerField(
        verbose_name=_('首次接种月龄')
    )
    
    # 加强针间隔（月）
    booster_interval_months = models.PositiveSmallIntegerField(
        default=12,
        verbose_name=_('加强针间隔月数')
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
        verbose_name = _('疫苗计划模板')
        verbose_name_plural = _('疫苗计划模板')
        db_table = 'knowledge_vaccine_schedule'
        ordering = ['pet_type', 'first_dose_months']
    
    def __str__(self):
        return f"{self.pet_type} - {self.vaccine_name}"


class HealthReminder(models.Model):
    """
    用户健康提醒记录
    关联宠物，记录下次提醒时间
    """
    
    REMINDER_TYPES = [
        ('vaccine', _('疫苗接种')),
        ('deworming', _('驱虫')),
        ('checkup', _('体检')),
        ('other', _('其他')),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='health_reminders',
        verbose_name=_('用户')
    )
    
    pet = models.ForeignKey(
        'pets.Pet',
        on_delete=models.CASCADE,
        related_name='health_reminders',
        verbose_name=_('宠物')
    )
    
    reminder_type = models.CharField(
        max_length=20,
        choices=REMINDER_TYPES,
        verbose_name=_('提醒类型')
    )
    
    title = models.CharField(
        max_length=100,
        verbose_name=_('标题')
    )
    
    description = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('描述')
    )
    
    # 下次提醒日期
    next_date = models.DateField(
        verbose_name=_('下次提醒日期')
    )
    
    # 是否已完成
    is_completed = models.BooleanField(
        default=False,
        verbose_name=_('是否已完成')
    )
    
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('完成时间')
    )
    
    # 完成后的下次提醒日期
    next_reminder_date = models.DateField(
        blank=True,
        null=True,
        verbose_name=_('下次提醒日期（完成后）')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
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
        verbose_name = _('健康提醒')
        verbose_name_plural = _('健康提醒')
        db_table = 'knowledge_health_reminder'
        ordering = ['next_date']
    
    def __str__(self):
        return f"{self.pet.name} - {self.title}"
    
    def mark_as_completed(self, next_date=None):
        """标记为已完成"""
        from django.utils import timezone
        self.is_completed = True
        self.completed_at = timezone.now()
        if next_date:
            self.next_reminder_date = next_date
        self.save()
