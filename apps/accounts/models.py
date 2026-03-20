"""
用户认证与账户管理 - 数据模型
定义用户角色、用户信息等模型
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator
from django.utils import timezone


class UserRole(models.TextChoices):
    """用户角色枚举类"""
    ADMIN = 'admin', _('管理员')
    PROVIDER = 'provider', _('服务商')
    PET_OWNER = 'pet_owner', _('宠物主人')


class User(AbstractUser):
    """
    自定义用户模型
    扩展Django默认用户模型，添加角色字段和其他必要信息
    """
    
    # 角色字段
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.PET_OWNER,
        verbose_name=_('用户角色')
    )
    
    # 手机号
    phone_regex = RegexValidator(
        regex=r'^1[3-9]\d{9}$',
        message=_('请输入有效的手机号码')
    )
    phone = models.CharField(
        validators=[phone_regex],
        max_length=11,
        blank=True,
        null=True,
        verbose_name=_('手机号码')
    )
    
    # 头像
    avatar = models.ImageField(
        upload_to='avatars/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('头像')
    )
    
    # 地址信息
    address = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('地址')
    )
    
    # 个人简介
    bio = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('个人简介')
    )
    
    # 账户状态
    is_verified = models.BooleanField(
        default=False,
        verbose_name=_('是否已认证')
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
        verbose_name = _('用户')
        verbose_name_plural = _('用户')
        db_table = 'accounts_user'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_admin(self):
        """检查是否为管理员"""
        return self.role == UserRole.ADMIN or self.is_superuser
    
    @property
    def is_provider(self):
        """检查是否为服务商"""
        return self.role == UserRole.PROVIDER
    
    @property
    def is_pet_owner(self):
        """检查是否为宠物主人"""
        return self.role == UserRole.PET_OWNER
    
    def get_full_name(self):
        """获取用户全名"""
        if self.first_name or self.last_name:
            return f"{self.last_name}{self.first_name}".strip()
        return self.username


class ProviderProfile(models.Model):
    """
    服务商详细资料模型
    存储服务商的额外信息，如公司名、服务范围等
    """
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='provider_profile',
        verbose_name=_('关联用户')
    )
    
    # 公司/店铺信息
    company_name = models.CharField(
        max_length=100,
        verbose_name=_('公司/店铺名称')
    )
    
    business_license = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('营业执照号')
    )
    
    # 服务类型（多选）
    service_types = models.ManyToManyField(
        'services.ServiceCategory',
        blank=True,
        verbose_name=_('服务类型')
    )
    
    # 营业时间
    business_hours = models.CharField(
        max_length=100,
        default='09:00-18:00',
        verbose_name=_('营业时间')
    )
    
    # 服务区域
    service_area = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('服务区域')
    )
    
    # 服务地址
    service_address = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('服务地址'),
        help_text=_('门店地址或服务地点')
    )
    
    # 评分统计
    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=5.0,
        verbose_name=_('综合评分')
    )
    
    review_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('评价数量')
    )
    
    # 订单统计
    total_orders = models.PositiveIntegerField(
        default=0,
        verbose_name=_('总订单数')
    )
    
    completed_orders = models.PositiveIntegerField(
        default=0,
        verbose_name=_('已完成订单')
    )
    
    # 认证状态
    is_approved = models.BooleanField(
        default=False,
        verbose_name=_('是否已通过审核')
    )
    
    approved_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('审核通过时间')
    )
    
    # 信誉等级
    class CreditLevel(models.TextChoices):
        BRONZE = 'bronze', _('铜牌')
        SILVER = 'silver', _('银牌')
        GOLD = 'gold', _('金牌')
        PLATINUM = 'platinum', _('铂金')
        DIAMOND = 'diamond', _('钻石')
    
    credit_level = models.CharField(
        max_length=20,
        choices=CreditLevel.choices,
        default=CreditLevel.BRONZE,
        verbose_name=_('信誉等级')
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
        verbose_name = _('服务商资料')
        verbose_name_plural = _('服务商资料')
        db_table = 'accounts_provider_profile'
        ordering = ['-rating', '-completed_orders']
    
    def __str__(self):
        return f"{self.company_name} - {self.user.username}"
    
    def update_rating(self):
        """更新服务商评分"""
        from apps.reviews.models import Review
        reviews = Review.objects.filter(order__service__provider=self.user)
        if reviews.exists():
            avg_rating = reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.rating = round(avg_rating, 1)
            self.review_count = reviews.count()
            self.save()
    
    def update_credit_level(self):
        """更新信誉等级"""
        # 根据评分和订单数计算等级
        if self.rating >= 4.8 and self.completed_orders >= 100:
            self.credit_level = self.CreditLevel.DIAMOND
        elif self.rating >= 4.5 and self.completed_orders >= 50:
            self.credit_level = self.CreditLevel.PLATINUM
        elif self.rating >= 4.0 and self.completed_orders >= 20:
            self.credit_level = self.CreditLevel.GOLD
        elif self.rating >= 3.5 and self.completed_orders >= 5:
            self.credit_level = self.CreditLevel.SILVER
        else:
            self.credit_level = self.CreditLevel.BRONZE
        self.save(update_fields=['credit_level'])


class PetOwnerProfile(models.Model):
    """
    宠物主人详细资料模型
    存储宠物主人的额外信息
    """
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='pet_owner_profile',
        verbose_name=_('关联用户')
    )
    
    # 宠物数量统计
    pet_count = models.PositiveIntegerField(
        default=0,
        verbose_name=_('宠物数量')
    )
    
    # 订单统计
    total_orders = models.PositiveIntegerField(
        default=0,
        verbose_name=_('总订单数')
    )
    
    # 偏好设置
    preferred_service_types = models.ManyToManyField(
        'services.ServiceCategory',
        blank=True,
        verbose_name=_('偏好服务类型')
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
        verbose_name = _('宠物主人资料')
        verbose_name_plural = _('宠物主人资料')
        db_table = 'accounts_pet_owner_profile'
    
    def __str__(self):
        return f"{self.user.username} 的宠物主人资料"
    
    def update_pet_count(self):
        """更新宠物数量"""
        from apps.pets.models import Pet
        self.pet_count = Pet.objects.filter(owner=self.user).count()
        self.save()


class ProviderApplicationStatus(models.TextChoices):
    """服务商申请状态枚举"""
    PENDING = 'pending', _('待审核')
    APPROVED = 'approved', _('已通过')
    REJECTED = 'rejected', _('已驳回')


class ProviderApplication(models.Model):
    """
    服务商申请表模型
    存储用户申请成为服务商的详细信息和审核状态
    """
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='provider_applications',
        verbose_name=_('申请人')
    )
    
    # 申请状态
    status = models.CharField(
        max_length=20,
        choices=ProviderApplicationStatus.choices,
        default=ProviderApplicationStatus.PENDING,
        verbose_name=_('申请状态')
    )
    
    # 基本信息
    company_name = models.CharField(
        max_length=100,
        verbose_name=_('公司/店铺名称')
    )
    
    business_license = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('营业执照号')
    )
    
    business_license_image = models.ImageField(
        upload_to='provider/licenses/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('营业执照图片')
    )
    
    # 联系人信息
    contact_name = models.CharField(
        max_length=50,
        verbose_name=_('联系人姓名')
    )
    
    contact_phone = models.CharField(
        max_length=11,
        verbose_name=_('联系人电话')
    )
    
    contact_email = models.EmailField(
        verbose_name=_('联系人邮箱')
    )
    
    # 服务信息
    service_types = models.ManyToManyField(
        'services.ServiceCategory',
        blank=True,
        verbose_name=_('服务类型')
    )
    
    service_description = models.TextField(
        verbose_name=_('服务描述'),
        help_text=_('请详细描述您提供的服务内容')
    )
    
    service_address = models.CharField(
        max_length=200,
        verbose_name=_('服务地址')
    )
    
    service_area = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('服务区域')
    )
    
    business_hours = models.CharField(
        max_length=100,
        default='09:00-18:00',
        verbose_name=_('营业时间')
    )
    
    # 资质证明
    id_card_front = models.ImageField(
        upload_to='provider/idcards/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('身份证正面')
    )
    
    id_card_back = models.ImageField(
        upload_to='provider/idcards/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('身份证反面')
    )
    
    qualification_images = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('资质证明图片'),
        help_text=_('其他相关资质证明图片列表')
    )
    
    # 审核信息
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_applications',
        verbose_name=_('审核人')
    )
    
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('审核时间')
    )
    
    review_note = models.TextField(
        blank=True,
        verbose_name=_('审核备注'),
        help_text=_('驳回时需要填写具体原因')
    )
    
    # 时间戳
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('申请时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )
    
    class Meta:
        verbose_name = _('服务商申请')
        verbose_name_plural = _('服务商申请')
        db_table = 'accounts_provider_application'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.company_name} - {self.user.username} ({self.get_status_display()})"
    
    def approve(self, admin_user):
        """通过申请"""
        self.status = ProviderApplicationStatus.APPROVED
        self.reviewed_by = admin_user
        self.reviewed_at = timezone.now()
        self.save()
        
        # 创建审核日志
        ProviderReviewLog.objects.create(
            application=self,
            reviewer=admin_user,
            action='approve',
            note=self.review_note
        )
        
        # 更新用户角色和认证状态
        self.user.role = UserRole.PROVIDER
        self.user.is_verified = True
        self.user.save()
        
        # 创建或更新服务商资料
        ProviderProfile.objects.update_or_create(
            user=self.user,
            defaults={
                'company_name': self.company_name,
                'business_license': self.business_license,
                'service_address': self.service_address,
                'service_area': self.service_area,
                'business_hours': self.business_hours,
                'is_approved': True,
                'approved_at': timezone.now()
            }
        )
        
        # 设置服务类型
        if self.service_types.exists():
            profile = self.user.provider_profile
            profile.service_types.set(self.service_types.all())
    
    def reject(self, admin_user, reason):
        """驳回申请"""
        self.status = ProviderApplicationStatus.REJECTED
        self.reviewed_by = admin_user
        self.reviewed_at = timezone.now()
        self.review_note = reason
        self.save()
        
        # 创建审核日志
        ProviderReviewLog.objects.create(
            application=self,
            reviewer=admin_user,
            action='reject',
            note=reason
        )


class ProviderReviewLog(models.Model):
    """
    服务商审核日志模型
    记录每次审核操作的详细信息
    """
    
    class ActionType(models.TextChoices):
        APPROVE = 'approve', _('通过')
        REJECT = 'reject', _('驳回')
        RESUBMIT = 'resubmit', _('重新提交')
    
    application = models.ForeignKey(
        ProviderApplication,
        on_delete=models.CASCADE,
        related_name='review_logs',
        verbose_name=_('关联申请')
    )
    
    reviewer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='provider_review_logs',
        verbose_name=_('审核人')
    )
    
    action = models.CharField(
        max_length=20,
        choices=ActionType.choices,
        verbose_name=_('操作类型')
    )
    
    note = models.TextField(
        blank=True,
        verbose_name=_('操作备注')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('操作时间')
    )
    
    class Meta:
        verbose_name = _('服务商审核日志')
        verbose_name_plural = _('服务商审核日志')
        db_table = 'accounts_provider_review_log'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.application.company_name} - {self.get_action_display()} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
