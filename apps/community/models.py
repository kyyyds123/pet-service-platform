"""
社区互动模块 - 数据模型
包含养宠笔记、问答咨询、宠物展示等功能
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class PostType(models.TextChoices):
    """帖子类型"""
    NOTE = 'note', _('养宠笔记')
    QUESTION = 'question', _('问答咨询')
    SHOWCASE = 'showcase', _('宠物展示')


class Post(models.Model):
    """
    社区帖子模型
    支持养宠笔记、问答咨询、宠物展示三种类型
    """
    
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_posts',
        verbose_name=_('作者')
    )
    
    post_type = models.CharField(
        max_length=20,
        choices=PostType.choices,
        default=PostType.NOTE,
        verbose_name=_('帖子类型')
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('标题')
    )
    
    content = models.TextField(
        max_length=5000,
        verbose_name=_('内容')
    )
    
    # 关联宠物（可选）
    pet = models.ForeignKey(
        'pets.Pet',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posts',
        verbose_name=_('关联宠物')
    )
    
    # 图片
    images = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('图片列表'),
        help_text=_('图片URL列表')
    )
    
    # 标签
    tags = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('标签')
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
    
    comment_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('评论数')
    )
    
    # 问答专用字段
    is_resolved = models.BooleanField(
        default=False,
        verbose_name=_('是否已解决'),
        help_text=_('问答类型专用')
    )
    
    best_answer_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name=_('最佳答案ID'),
        help_text=_('问答类型专用')
    )
    
    # 审核状态
    class ReviewStatus(models.TextChoices):
        PENDING = 'pending', _('待审核')
        APPROVED = 'approved', _('已通过')
        REJECTED = 'rejected', _('已拒绝')
    
    review_status = models.CharField(
        max_length=20,
        choices=ReviewStatus.choices,
        default=ReviewStatus.APPROVED,
        verbose_name=_('审核状态')
    )
    
    review_note = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('审核备注')
    )
    
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_posts',
        verbose_name=_('审核人')
    )
    
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('审核时间')
    )
    
    # 状态
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否显示')
    )
    
    is_featured = models.BooleanField(
        default=False,
        verbose_name=_('是否推荐')
    )
    
    # 置顶
    is_pinned = models.BooleanField(
        default=False,
        verbose_name=_('是否置顶')
    )
    
    pinned_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('置顶时间')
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
        verbose_name = _('社区帖子')
        verbose_name_plural = _('社区帖子')
        db_table = 'community_post'
        ordering = ['-is_featured', '-created_at']
    
    def __str__(self):
        return f"{self.get_post_type_display()}: {self.title}"
    
    def increment_view(self):
        """增加浏览数"""
        self.view_count += 1
        self.save(update_fields=['view_count'])
    
    def update_comment_count(self):
        """更新评论数"""
        self.comment_count = self.comments.filter(is_active=True).count()
        self.save(update_fields=['comment_count'])


class PostComment(models.Model):
    """
    帖子评论模型
    """
    
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name=_('帖子')
    )
    
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_comments',
        verbose_name=_('作者')
    )
    
    # 回复评论（支持二级回复）
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name=_('回复对象')
    )
    
    content = models.TextField(
        max_length=1000,
        verbose_name=_('内容')
    )
    
    like_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('点赞数')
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
        verbose_name = _('帖子评论')
        verbose_name_plural = _('帖子评论')
        db_table = 'community_comment'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.author.username} 的评论"


class PostLike(models.Model):
    """
    帖子点赞记录
    """
    
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name=_('帖子')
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
        verbose_name = _('帖子点赞')
        verbose_name_plural = _('帖子点赞')
        db_table = 'community_post_like'
        unique_together = ['post', 'user']
    
    def __str__(self):
        return f"{self.user.username} 点赞了 {self.post.title}"


class CommentLike(models.Model):
    """
    评论点赞记录
    """
    
    comment = models.ForeignKey(
        PostComment,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name=_('评论')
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
        verbose_name = _('评论点赞')
        verbose_name_plural = _('评论点赞')
        db_table = 'community_comment_like'
        unique_together = ['comment', 'user']


class PetShowcase(models.Model):
    """
    宠物展示专用模型（扩展功能）
    用于宠物相册、宠物日常展示
    """
    
    pet = models.ForeignKey(
        'pets.Pet',
        on_delete=models.CASCADE,
        related_name='showcases',
        verbose_name=_('宠物')
    )
    
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pet_showcases',
        verbose_name=_('主人')
    )
    
    title = models.CharField(
        max_length=100,
        verbose_name=_('标题')
    )
    
    description = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name=_('描述')
    )
    
    images = models.JSONField(
        default=list,
        verbose_name=_('图片列表')
    )
    
    like_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('点赞数')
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
        verbose_name = _('宠物展示')
        verbose_name_plural = _('宠物展示')
        db_table = 'community_showcase'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.pet.name} 的展示: {self.title}"
