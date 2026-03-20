"""
订单管理 - 数据模型
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class OrderStatus(models.TextChoices):
    """订单状态枚举"""
    PENDING = 'pending', _('待确认')
    CONFIRMED = 'confirmed', _('已确认')
    IN_PROGRESS = 'in_progress', _('服务中')
    COMPLETED = 'completed', _('已完成')
    CANCELLED = 'cancelled', _('已取消')
    REFUNDED = 'refunded', _('已退款')


class Order(models.Model):
    """
    订单模型
    记录宠物主人与服务商之间的服务订单
    """
    
    # 订单编号
    order_number = models.CharField(
        max_length=20,
        unique=True,
        verbose_name=_('订单编号')
    )
    
    # 关联信息
    pet_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders_as_owner',
        limit_choices_to={'role': 'pet_owner'},
        verbose_name=_('宠物主人')
    )
    
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders_as_provider',
        limit_choices_to={'role': 'provider'},
        verbose_name=_('服务商')
    )
    
    service = models.ForeignKey(
        'services.Service',
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders',
        verbose_name=_('服务项目')
    )
    
    pet = models.ForeignKey(
        'pets.Pet',
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders',
        verbose_name=_('宠物')
    )
    
    # 订单信息
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        verbose_name=_('订单状态')
    )
    
    service_date = models.DateField(
        verbose_name=_('服务日期')
    )
    
    service_time = models.TimeField(
        verbose_name=_('服务时间')
    )
    
    # 价格信息
    service_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('服务价格')
    )
    
    additional_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_('附加费用')
    )
    
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_('优惠金额')
    )
    
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('订单总额')
    )
    
    # 备注
    pet_owner_notes = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('宠物主人备注')
    )
    
    provider_notes = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('服务商备注')
    )
    
    # 地址信息
    address = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('服务地址')
    )
    
    contact_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_('联系电话')
    )
    
    # 时间戳
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    confirmed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('确认时间')
    )
    
    started_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('开始时间')
    )
    
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('完成时间')
    )
    
    cancelled_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('取消时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )
    
    class Meta:
        verbose_name = _('订单')
        verbose_name_plural = _('订单')
        db_table = 'orders_order'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"订单 {self.order_number}"
    
    def save(self, *args, **kwargs):
        """保存时生成订单编号"""
        if not self.order_number:
            from datetime import datetime
            import random
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            random_num = random.randint(1000, 9999)
            self.order_number = f"ORD{timestamp}{random_num}"
        
        # 计算订单总额
        self.total_amount = (
            self.service_price + 
            self.additional_fee - 
            self.discount_amount
        )
        
        super().save(*args, **kwargs)
    
    def can_cancel(self):
        """检查订单是否可以取消"""
        return self.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]
    
    def can_review(self):
        """检查订单是否可以评价"""
        return self.status == OrderStatus.COMPLETED


class OrderStatusHistory(models.Model):
    """
    订单状态历史记录
    记录订单状态变更历史
    """
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name=_('订单')
    )
    
    old_status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        verbose_name=_('原状态')
    )
    
    new_status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        verbose_name=_('新状态')
    )
    
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name=_('操作人')
    )
    
    remarks = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('备注')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('变更时间')
    )
    
    class Meta:
        verbose_name = _('订单状态历史')
        verbose_name_plural = _('订单状态历史')
        db_table = 'orders_status_history'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.order.order_number}: {self.old_status} -> {self.new_status}"
