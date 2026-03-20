"""
初始化数据脚本
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pet.settings')
django.setup()

from apps.services.models import ServiceCategory
from apps.dashboard.models import SiteConfig
from apps.knowledge.models import KnowledgeCategory, VaccineSchedule
from apps.support.models import FAQCategory, FAQ

# 创建站点配置
SiteConfig.objects.get_or_create(
    pk=1,
    defaults={
        'site_name': '社区宠物服务平台',
        'site_slogan': '让宠物生活更美好',
        'contact_phone': '400-123-4567',
        'contact_email': 'service@petcommunity.com',
        'footer_info': '社区宠物服务平台 - 连接每一位宠物主人与专业服务商'
    }
)
print('Site config created')

# 创建服务分类
categories = [
    {'name': '宠物美容', 'slug': 'pet-grooming', 'icon': 'scissors', 'description': '专业宠物美容服务，包括洗澡、剪毛、造型等'},
    {'name': '宠物医疗', 'slug': 'pet-medical', 'icon': 'heart-pulse', 'description': '专业宠物医疗服务，包括疫苗接种、体检、治疗等'},
    {'name': '宠物寄养', 'slug': 'pet-boarding', 'icon': 'house-heart', 'description': '安全舒适的宠物寄养服务'},
    {'name': '宠物训练', 'slug': 'pet-training', 'icon': 'award', 'description': '专业宠物训练课程，培养良好行为习惯'},
    {'name': '宠物摄影', 'slug': 'pet-photography', 'icon': 'camera', 'description': '专业宠物摄影服务，记录美好瞬间'},
    {'name': '宠物用品', 'slug': 'pet-supplies', 'icon': 'bag', 'description': '优质宠物用品销售'},
    {'name': '宠物托运', 'slug': 'pet-transport', 'icon': 'truck', 'description': '安全可靠的宠物托运服务'},
    {'name': '宠物殡葬', 'slug': 'pet-funeral', 'icon': 'flower1', 'description': '尊重生命的宠物殡葬服务'},
]

for cat_data in categories:
    ServiceCategory.objects.get_or_create(
        slug=cat_data['slug'],
        defaults=cat_data
    )

print(f'Created {len(categories)} service categories')

# 创建知识库分类
knowledge_categories = [
    {'name': '疫苗接种', 'slug': 'vaccine', 'description': '宠物疫苗接种知识与时间表'},
    {'name': '喂养常识', 'slug': 'feeding', 'description': '宠物日常喂养指南'},
    {'name': '健康护理', 'slug': 'health', 'description': '宠物健康护理知识'},
    {'name': '行为训练', 'slug': 'training', 'description': '宠物行为训练技巧'},
    {'name': '疾病预防', 'slug': 'disease', 'description': '宠物常见疾病预防'},
]

for cat_data in knowledge_categories:
    KnowledgeCategory.objects.get_or_create(
        slug=cat_data['slug'],
        defaults=cat_data
    )

print(f'Created {len(knowledge_categories)} knowledge categories')

# 创建疫苗计划模板
vaccine_schedules = [
    {'pet_type': 'dog', 'vaccine_name': '犬瘟热疫苗', 'first_dose_months': 2, 'booster_interval_months': 12},
    {'pet_type': 'dog', 'vaccine_name': '细小病毒疫苗', 'first_dose_months': 2, 'booster_interval_months': 12},
    {'pet_type': 'dog', 'vaccine_name': '狂犬疫苗', 'first_dose_months': 3, 'booster_interval_months': 12},
    {'pet_type': 'cat', 'vaccine_name': '猫三联疫苗', 'first_dose_months': 2, 'booster_interval_months': 12},
    {'pet_type': 'cat', 'vaccine_name': '狂犬疫苗', 'first_dose_months': 3, 'booster_interval_months': 12},
]

for schedule_data in vaccine_schedules:
    VaccineSchedule.objects.get_or_create(
        pet_type=schedule_data['pet_type'],
        vaccine_name=schedule_data['vaccine_name'],
        defaults=schedule_data
    )

print(f'Created {len(vaccine_schedules)} vaccine schedules')

# 创建FAQ分类
faq_categories = [
    {'name': '账户相关', 'description': '注册、登录、账户设置等问题'},
    {'name': '订单相关', 'description': '下单、支付、退款等问题'},
    {'name': '服务相关', 'description': '服务预约、服务流程等问题'},
    {'name': '宠物档案', 'description': '宠物信息、健康记录等问题'},
]

for cat_data in faq_categories:
    FAQCategory.objects.get_or_create(
        name=cat_data['name'],
        defaults=cat_data
    )

print(f'Created {len(faq_categories)} FAQ categories')

# 创建FAQ
faqs = [
    {
        'category_name': '账户相关',
        'question': '如何注册账户？',
        'answer': '点击页面右上角的"注册"按钮，填写用户名、邮箱、密码等信息，选择您的身份（宠物主人或服务商），提交即可完成注册。',
        'keywords': ['注册', '账户', 'signup']
    },
    {
        'category_name': '账户相关',
        'question': '忘记密码怎么办？',
        'answer': '在登录页面点击"忘记密码"，输入您的注册邮箱，我们会发送密码重置链接到您的邮箱。',
        'keywords': ['密码', '忘记', '重置', 'password']
    },
    {
        'category_name': '订单相关',
        'question': '如何预约服务？',
        'answer': '浏览服务列表，选择您需要的服务，点击"立即预约"，选择您的宠物、服务时间，填写联系信息，提交订单即可。',
        'keywords': ['预约', '订单', '服务', 'booking']
    },
    {
        'category_name': '订单相关',
        'question': '可以取消订单吗？',
        'answer': '可以。在订单详情页点击"取消订单"按钮即可。请注意，服务开始前24小时内取消可能会产生取消费用。',
        'keywords': ['取消', '订单', '退款', 'cancel']
    },
    {
        'category_name': '服务相关',
        'question': '如何联系服务商？',
        'answer': '您可以在服务详情页查看服务商的联系方式，或在订单确认后通过订单页面的联系方式与服务商沟通。',
        'keywords': ['联系', '服务商', '沟通', 'contact']
    },
    {
        'category_name': '宠物档案',
        'question': '如何添加宠物信息？',
        'answer': '登录后点击"我的宠物"，然后点击"添加宠物"按钮，填写宠物的基本信息、上传照片，保存即可。',
        'keywords': ['宠物', '添加', '档案', 'pet']
    },
]

for faq_data in faqs:
    category = FAQCategory.objects.filter(name=faq_data['category_name']).first()
    if category:
        FAQ.objects.get_or_create(
            question=faq_data['question'],
            defaults={
                'category': category,
                'answer': faq_data['answer'],
                'keywords': faq_data['keywords']
            }
        )

print(f'Created {len(faqs)} FAQs')

print('Initialization completed!')
