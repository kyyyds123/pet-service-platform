"""
服务管理 - 数据模型
定义服务分类、服务项目等模型
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class ServiceCategory(models.Model):
    """
    服务分类模型
    定义宠物服务的类别，如美容、医疗、寄养等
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
        verbose_name=_('图标类名'),
        help_text=_('FontAwesome图标类名，如：fa-scissors')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    class Meta:
        verbose_name = _('服务分类')
        verbose_name_plural = _('服务分类')
        db_table = 'services_category'
        ordering = ['sort_order', 'name']
    
    def __str__(self):
        return self.name


class Service(models.Model):
    """
    服务项目模型
    服务商提供的具体服务项目
    """
    
    # 服务状态
    class Status(models.TextChoices):
        DRAFT = 'draft', _('草稿')           # 草稿状态，服务商可编辑
        PENDING = 'pending', _('待审核')     # 已提交审核，等待管理员审核
        ACTIVE = 'active', _('已上架')       # 审核通过，已上架
        INACTIVE = 'inactive', _('已下架')   # 服务商主动下架
        REJECTED = 'rejected', _('已拒绝')   # 审核被拒绝
    
    # 关联信息
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='services',
        limit_choices_to={'role': 'provider'},
        verbose_name=_('服务商')
    )
    
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='services',
        verbose_name=_('服务分类')
    )
    
    # 基本信息
    name = models.CharField(
        max_length=100,
        verbose_name=_('服务名称')
    )
    
    slug = models.SlugField(
        max_length=100,
        blank=True,
        verbose_name=_('URL标识')
    )
    
    description = models.TextField(
        max_length=2000,
        verbose_name=_('服务描述')
    )
    
    # 价格信息
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('价格')
    )
    
    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('原价')
    )
    
    # 服务时长（分钟）
    duration = models.PositiveSmallIntegerField(
        default=60,
        verbose_name=_('服务时长（分钟）')
    )
    
    # 适用宠物类型
    applicable_pet_types = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('适用宠物类型'),
        help_text=_('例如：["dog", "cat"]')
    )
    
    # 服务图片
    image = models.ImageField(
        upload_to='services/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('服务图片')
    )
    
    # 服务详情
    includes = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name=_('服务内容'),
        help_text=_('详细描述服务包含的项目')
    )
    
    requirements = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name=_('注意事项'),
        help_text=_('宠物主人需要准备的物品或注意事项')
    )
    
    # 状态
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,  # 默认为草稿状态
        verbose_name=_('服务状态')
    )
    
    # 审核信息
    review_note = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('审核备注'),
        help_text=_('管理员审核时填写的备注')
    )
    
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_services',
        verbose_name=_('审核人'),
        limit_choices_to={'role': 'admin'}
    )
    
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('审核时间')
    )
    
    is_featured = models.BooleanField(
        default=False,
        verbose_name=_('推荐服务')
    )
    
    # 统计信息
    view_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('浏览次数')
    )
    
    order_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('订单数量')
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
        verbose_name = _('服务项目')
        verbose_name_plural = _('服务项目')
        db_table = 'services_service'
        ordering = ['-is_featured', '-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.provider.username}"
    
    def get_applicable_pet_types_display(self):
        """获取适用宠物类型的显示文本"""
        from apps.pets.models import PetType
        type_map = dict(PetType.choices)
        return [type_map.get(t, t) for t in self.applicable_pet_types]
    
    def increment_view_count(self):
        """增加浏览次数"""
        self.view_count += 1
        self.save(update_fields=['view_count'])
    
    def get_discount_percentage(self):
        """获取折扣百分比"""
        if self.original_price and self.original_price > self.price:
            discount = ((self.original_price - self.price) / self.original_price) * 100
            return round(discount)
        return 0


class ServicePackage(models.Model):
    """
    服务套餐模型
    将多个服务组合成套餐
    """
    
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='service_packages',
        limit_choices_to={'role': 'provider'},
        verbose_name=_('服务商')
    )
    
    name = models.CharField(
        max_length=100,
        verbose_name=_('套餐名称')
    )
    
    description = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name=_('套餐描述')
    )
    
    services = models.ManyToManyField(
        Service,
        related_name='packages',
        verbose_name=_('包含服务')
    )
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('套餐价格')
    )
    
    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('原价')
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
        verbose_name = _('服务套餐')
        verbose_name_plural = _('服务套餐')
        db_table = 'services_package'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.provider.username}"
    
    def calculate_savings(self):
        """计算节省金额"""
        if self.original_price > self.price:
            return self.original_price - self.price
        return 0


class ServiceAvailability(models.Model):
    """
    服务可用时间模型
    定义服务商的可预约时间段
    """
    
    class WeekDay(models.IntegerChoices):
        MONDAY = 0, _('周一')
        TUESDAY = 1, _('周二')
        WEDNESDAY = 2, _('周三')
        THURSDAY = 3, _('周四')
        FRIDAY = 4, _('周五')
        SATURDAY = 5, _('周六')
        SUNDAY = 6, _('周日')
    
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='availability_slots',
        limit_choices_to={'role': 'provider'},
        verbose_name=_('服务商')
    )
    
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='availability_slots',
        blank=True,
        null=True,
        verbose_name=_('特定服务')
    )
    
    weekday = models.SmallIntegerField(
        choices=WeekDay.choices,
        verbose_name=_('星期')
    )
    
    start_time = models.TimeField(
        verbose_name=_('开始时间')
    )
    
    end_time = models.TimeField(
        verbose_name=_('结束时间')
    )
    
    is_available = models.BooleanField(
        default=True,
        verbose_name=_('是否可用')
    )
    
    max_bookings = models.PositiveSmallIntegerField(
        default=1,
        verbose_name=_('最大预约数')
    )
    
    class Meta:
        verbose_name = _('服务时间')
        verbose_name_plural = _('服务时间')
        db_table = 'services_availability'
        ordering = ['weekday', 'start_time']
        unique_together = ['provider', 'service', 'weekday', 'start_time']
    
    def __str__(self):
        day_name = self.get_weekday_display()
        return f"{self.provider.username} - {day_name} {self.start_time.strftime('%H:%M')}"


class ServiceFavorite(models.Model):
    """
    服务收藏模型
    用户收藏感兴趣的服务
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorite_services',
        verbose_name=_('用户')
    )
    
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='favorited_by',
        verbose_name=_('服务')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('收藏时间')
    )
    
    class Meta:
        verbose_name = _('服务收藏')
        verbose_name_plural = _('服务收藏')
        db_table = 'services_favorite'
        unique_together = ['user', 'service']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} 收藏了 {self.service.name}"


class ServiceReviewHistory(models.Model):
    """
    服务审核历史记录
    """
    
    class Action(models.TextChoices):
        SUBMIT = 'submit', _('提交审核')
        APPROVE = 'approve', _('通过审核')
        REJECT = 'reject', _('拒绝审核')
        ACTIVATE = 'activate', _('上架')
        DEACTIVATE = 'deactivate', _('下架')
    
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='review_history',
        verbose_name=_('服务')
    )
    
    action = models.CharField(
        max_length=20,
        choices=Action.choices,
        verbose_name=_('操作')
    )
    
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name=_('操作人')
    )
    
    note = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('备注')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('操作时间')
    )
    
    class Meta:
        verbose_name = _('服务审核历史')
        verbose_name_plural = _('服务审核历史')
        db_table = 'services_review_history'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.service.name} - {self.get_action_display()}"
