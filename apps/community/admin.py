"""
社区互动模块 - 后台管理
"""

from django.contrib import admin
from django.utils import timezone
from .models import Post, PostComment, PostLike, CommentLike, PetShowcase


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'post_type', 'author', 'review_status', 'is_pinned', 'like_count', 'comment_count', 'is_active', 'created_at']
    list_filter = ['post_type', 'review_status', 'is_active', 'is_featured', 'is_pinned', 'created_at']
    search_fields = ['title', 'content', 'author__username']
    list_select_related = ['author', 'reviewed_by']
    actions = ['approve_posts', 'reject_posts', 'pin_posts', 'unpin_posts']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('title', 'content', 'post_type', 'author', 'pet')
        }),
        ('审核信息', {
            'fields': ('review_status', 'review_note', 'reviewed_by', 'reviewed_at'),
            'classes': ('collapse',)
        }),
        ('状态设置', {
            'fields': ('is_active', 'is_featured', 'is_pinned', 'pinned_at')
        }),
        ('统计信息', {
            'fields': ('view_count', 'like_count', 'comment_count'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['reviewed_at', 'pinned_at', 'view_count', 'like_count', 'comment_count']
    
    def approve_posts(self, request, queryset):
        """批量通过审核"""
        queryset.update(
            review_status=Post.ReviewStatus.APPROVED,
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )
        self.message_user(request, f'已通过 {queryset.count()} 个帖子的审核')
    approve_posts.short_description = '批量通过审核'
    
    def reject_posts(self, request, queryset):
        """批量拒绝审核"""
        queryset.update(
            review_status=Post.ReviewStatus.REJECTED,
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )
        self.message_user(request, f'已拒绝 {queryset.count()} 个帖子的审核')
    reject_posts.short_description = '批量拒绝审核'
    
    def pin_posts(self, request, queryset):
        """批量置顶"""
        queryset.update(is_pinned=True, pinned_at=timezone.now())
        self.message_user(request, f'已置顶 {queryset.count()} 个帖子')
    pin_posts.short_description = '批量置顶'
    
    def unpin_posts(self, request, queryset):
        """批量取消置顶"""
        queryset.update(is_pinned=False, pinned_at=None)
        self.message_user(request, f'已取消置顶 {queryset.count()} 个帖子')
    unpin_posts.short_description = '批量取消置顶'


@admin.register(PostComment)
class PostCommentAdmin(admin.ModelAdmin):
    list_display = ['post', 'author', 'content', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['content', 'author__username']


@admin.register(PetShowcase)
class PetShowcaseAdmin(admin.ModelAdmin):
    list_display = ['title', 'pet', 'owner', 'like_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'description']
