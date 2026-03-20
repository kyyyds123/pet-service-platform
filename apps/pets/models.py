"""
宠物管理 - 数据模型
定义宠物、宠物品种、健康记录等模型
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class PetType(models.TextChoices):
    """宠物类型枚举"""
    DOG = 'dog', _('狗狗')
    CAT = 'cat', _('猫咪')
    BIRD = 'bird', _('鸟类')
    FISH = 'fish', _('鱼类')
    RODENT = 'rodent', _('小宠')
    REPTILE = 'reptile', _('爬宠')
    OTHER = 'other', _('其他')


class PetGender(models.TextChoices):
    """宠物性别枚举"""
    MALE = 'male', _('公')
    FEMALE = 'female', _('母')
    UNKNOWN = 'unknown', _('未知')


class PetSize(models.TextChoices):
    """宠物体型枚举"""
    SMALL = 'small', _('小型')
    MEDIUM = 'medium', _('中型')
    LARGE = 'large', _('大型')


class Pet(models.Model):
    """
    宠物模型
    存储宠物的基本信息
    """
    
    # 关联主人
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pets',
        verbose_name=_('主人')
    )
    
    # 基本信息
    name = models.CharField(
        max_length=50,
        verbose_name=_('宠物名字')
    )
    
    pet_type = models.CharField(
        max_length=20,
        choices=PetType.choices,
        default=PetType.DOG,
        verbose_name=_('宠物类型')
    )
    
    breed = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('品种')
    )
    
    gender = models.CharField(
        max_length=10,
        choices=PetGender.choices,
        default=PetGender.UNKNOWN,
        verbose_name=_('性别')
    )
    
    # 年龄信息
    birth_date = models.DateField(
        blank=True,
        null=True,
        verbose_name=_('出生日期')
    )
    
    age_years = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_('年龄（年）')
    )
    
    age_months = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_('年龄（月）')
    )
    
    # 体型特征
    size = models.CharField(
        max_length=10,
        choices=PetSize.choices,
        blank=True,
        verbose_name=_('体型')
    )
    
    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('体重（kg）')
    )
    
    color = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('毛色/颜色')
    )
    
    # 照片
    photo = models.ImageField(
        upload_to='pets/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('宠物照片')
    )
    
    # 健康信息
    is_neutered = models.BooleanField(
        default=False,
        verbose_name=_('是否绝育')
    )
    
    medical_notes = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name=_('医疗备注'),
        help_text=_('过敏史、慢性疾病、用药情况等')
    )
    
    # 性格描述
    personality = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('性格特点')
    )
    
    # 特殊需求
    special_needs = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('特殊需求')
    )
    
    # 状态
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否活跃')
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
        verbose_name = _('宠物')
        verbose_name_plural = _('宠物')
        db_table = 'pets_pet'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_pet_type_display()})"
    
    def get_age_display(self):
        """获取年龄显示文本"""
        if self.birth_date:
            from datetime import date
            today = date.today()
            age_days = (today - self.birth_date).days
            years = age_days // 365
            months = (age_days % 365) // 30
            
            if years > 0:
                return f"{years}岁{months}个月"
            else:
                return f"{months}个月"
        
        if self.age_years > 0:
            return f"{self.age_years}岁{self.age_months}个月"
        elif self.age_months > 0:
            return f"{self.age_months}个月"
        else:
            return "年龄未知"
    
    def get_full_info(self):
        """获取宠物完整信息摘要"""
        info = f"{self.name} - {self.get_pet_type_display()}"
        if self.breed:
            info += f" ({self.breed})"
        info += f" - {self.get_age_display()}"
        return info


class PetHealthRecord(models.Model):
    """
    宠物健康记录模型
    记录疫苗接种、体检、疾病等健康信息
    """
    
    RECORD_TYPES = [
        ('vaccination', _('疫苗接种')),
        ('deworming', _('驱虫')),
        ('checkup', _('体检')),
        ('illness', _('疾病')),
        ('surgery', _('手术')),
        ('medication', _('用药')),
        ('other', _('其他')),
    ]
    
    pet = models.ForeignKey(
        Pet,
        on_delete=models.CASCADE,
        related_name='health_records',
        verbose_name=_('宠物')
    )
    
    record_type = models.CharField(
        max_length=20,
        choices=RECORD_TYPES,
        verbose_name=_('记录类型')
    )
    
    title = models.CharField(
        max_length=100,
        verbose_name=_('标题')
    )
    
    description = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name=_('详细描述')
    )
    
    record_date = models.DateField(
        verbose_name=_('记录日期')
    )
    
    next_due_date = models.DateField(
        blank=True,
        null=True,
        verbose_name=_('下次提醒日期')
    )
    
    veterinarian = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('兽医/医院')
    )
    
    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('费用')
    )
    
    attachments = models.FileField(
        upload_to='pet_health/%Y/%m/',
        blank=True,
        null=True,
        verbose_name=_('附件')
    )
    
    notes = models.TextField(
        max_length=500,
        blank=True,
        verbose_name=_('备注')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    class Meta:
        verbose_name = _('健康记录')
        verbose_name_plural = _('健康记录')
        db_table = 'pets_health_record'
        ordering = ['-record_date']
    
    def __str__(self):
        return f"{self.pet.name} - {self.get_record_type_display()} - {self.title}"


class PetPhoto(models.Model):
    """
    宠物相册模型
    存储宠物的多张照片
    """
    
    pet = models.ForeignKey(
        Pet,
        on_delete=models.CASCADE,
        related_name='photos',
        verbose_name=_('宠物')
    )
    
    image = models.ImageField(
        upload_to='pet_photos/%Y/%m/',
        verbose_name=_('照片')
    )
    
    caption = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('照片说明')
    )
    
    is_primary = models.BooleanField(
        default=False,
        verbose_name=_('设为主图')
    )
    
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('上传时间')
    )
    
    class Meta:
        verbose_name = _('宠物照片')
        verbose_name_plural = _('宠物照片')
        db_table = 'pets_photo'
        ordering = ['-is_primary', '-uploaded_at']
    
    def __str__(self):
        return f"{self.pet.name}的照片"
    
    def save(self, *args, **kwargs):
        """保存时，如果设为主图，取消其他主图"""
        if self.is_primary:
            PetPhoto.objects.filter(pet=self.pet, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)
