"""
智能客服与FAQ模块 - 数据模型
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class FAQCategory(models.Model):
    """
    FAQ分类
    """
    
    name = models.CharField(
        max_length=50,
        verbose_name=_('分类名称')
    )
    
    description = models.TextField(
        max_length=200,
        blank=True,
        verbose_name=_('描述')
    )
    
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    class Meta:
        verbose_name = _('FAQ分类')
        verbose_name_plural = _('FAQ分类')
        db_table = 'support_faq_category'
        ordering = ['sort_order']
    
    def __str__(self):
        return self.name


class FAQ(models.Model):
    """
    常见问题
    """
    
    category = models.ForeignKey(
        FAQCategory,
        on_delete=models.CASCADE,
        related_name='faqs',
        verbose_name=_('分类')
    )
    
    question = models.CharField(
        max_length=500,
        verbose_name=_('问题')
    )
    
    answer = models.TextField(
        verbose_name=_('答案')
    )
    
    # 关键词（用于智能匹配）
    keywords = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('关键词'),
        help_text=_('用于智能匹配的问题关键词')
    )
    
    # 统计
    view_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('查看次数')
    )
    
    helpful_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('有帮助次数')
    )
    
    not_helpful_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('无帮助次数')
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
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )
    
    class Meta:
        verbose_name = _('FAQ')
        verbose_name_plural = _('FAQ')
        db_table = 'support_faq'
        ordering = ['sort_order', '-view_count']
    
    def __str__(self):
        return self.question[:50]
    
    def increment_view(self):
        """增加查看次数"""
        self.view_count += 1
        self.save(update_fields=['view_count'])


class ChatSession(models.Model):
    """
    客服会话记录
    """
    
    SESSION_STATUS = [
        ('active', _('进行中')),
        ('closed', _('已关闭')),
        ('pending', _('等待人工')),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_sessions',
        verbose_name=_('用户')
    )
    
    session_id = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('会话ID')
    )
    
    status = models.CharField(
        max_length=20,
        choices=SESSION_STATUS,
        default='active',
        verbose_name=_('状态')
    )
    
    # 会话主题
    subject = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('主题')
    )
    
    # 是否已转人工
    is_transferred = models.BooleanField(
        default=False,
        verbose_name=_('是否转人工')
    )
    
    # 人工客服
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='handled_sessions',
        verbose_name=_('人工客服')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    closed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('关闭时间')
    )
    
    class Meta:
        verbose_name = _('客服会话')
        verbose_name_plural = _('客服会话')
        db_table = 'support_chat_session'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"会话 {self.session_id}"


class ChatMessage(models.Model):
    """
    聊天消息
    """
    
    MESSAGE_TYPES = [
        ('user', _('用户')),
        ('bot', _('机器人')),
        ('agent', _('人工客服')),
        ('system', _('系统')),
    ]
    
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_('会话')
    )
    
    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPES,
        verbose_name=_('消息类型')
    )
    
    content = models.TextField(
        verbose_name=_('内容')
    )
    
    # 关联的FAQ（如果是机器人回复）
    related_faq = models.ForeignKey(
        FAQ,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('关联FAQ')
    )
    
    # 是否已读
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('是否已读')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    class Meta:
        verbose_name = _('聊天消息')
        verbose_name_plural = _('聊天消息')
        db_table = 'support_chat_message'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.get_message_type_display()}: {self.content[:30]}"


class QuickReply(models.Model):
    """
    快捷回复模板
    用于人工客服快速回复
    """
    
    title = models.CharField(
        max_length=100,
        verbose_name=_('标题')
    )
    
    content = models.TextField(
        verbose_name=_('内容')
    )
    
    # 适用场景标签
    tags = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('标签')
    )
    
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    class Meta:
        verbose_name = _('快捷回复')
        verbose_name_plural = _('快捷回复')
        db_table = 'support_quick_reply'
        ordering = ['sort_order']
    
    def __str__(self):
        return self.title
