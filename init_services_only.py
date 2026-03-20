#!/usr/bin/env python
"""
初始化服务项目数据脚本
插入示例服务项目
"""

import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pet.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.accounts.models import User
from apps.services.models import ServiceCategory, Service


def create_sample_services():
    """创建示例服务项目"""
    
    # 获取一个服务商用户
    provider = User.objects.filter(role='provider').first()
    if not provider:
        provider = User.objects.filter(is_superuser=True).first()
    if not provider:
        print("错误: 没有找到合适的用户作为服务商")
        return
    
    print(f"使用服务商: {provider.username}\n")
    
    # 定义所有服务数据 (使用实际的分类slug)
    all_services = [
        # 医疗类服务
        {
            'category_slug': 'pet-medical',
            'services': [
                {
                    'name': '基础体检套餐',
                    'description': '包含体温、体重、心肺听诊、口腔检查、皮肤检查等基础项目，全面了解宠物健康状况。',
                    'price': 128,
                    'duration': 30,
                    'applicable_pet_types': ['dog', 'cat', 'rabbit', 'bird'],
                    'includes': '体温测量、体重测量、心肺听诊、口腔检查、皮肤检查、耳道检查、眼部检查',
                    'requirements': '请携带宠物疫苗本，宠物需保持安静状态'
                },
                {
                    'name': '年度疫苗接种',
                    'description': '专业疫苗接种服务，包含狂犬疫苗和核心疫苗，建立完整免疫档案。',
                    'price': 198,
                    'duration': 20,
                    'applicable_pet_types': ['dog', 'cat'],
                    'includes': '狂犬疫苗、核心疫苗接种、健康评估、疫苗本记录',
                    'requirements': '宠物需健康状态良好，接种前需进行基础体检'
                },
                {
                    'name': '驱虫服务',
                    'description': '体内外驱虫一站式服务，使用进口驱虫药，安全有效。',
                    'price': 88,
                    'duration': 15,
                    'applicable_pet_types': ['dog', 'cat', 'rabbit'],
                    'includes': '体外驱虫、体内驱虫、驱虫指导',
                    'requirements': '宠物体重需达到驱虫药使用标准'
                },
                {
                    'name': '皮肤病诊疗',
                    'description': '专业皮肤病诊断和治疗，包含真菌、细菌、寄生虫等检测。',
                    'price': 268,
                    'duration': 45,
                    'applicable_pet_types': ['dog', 'cat'],
                    'includes': '皮肤镜检查、真菌培养、细菌培养、治疗方案制定',
                    'requirements': '请勿提前给宠物洗澡，保持皮肤原状便于检查'
                },
                {
                    'name': '绝育手术',
                    'description': '专业绝育手术服务，包含术前检查、手术、术后护理全套服务。',
                    'price': 688,
                    'duration': 120,
                    'applicable_pet_types': ['dog', 'cat', 'rabbit'],
                    'includes': '术前检查、麻醉、手术、术后消炎、伊丽莎白圈、术后复查',
                    'requirements': '宠物需空腹6-8小时，术前需进行血常规检查'
                }
            ]
        },
        # 美容类服务
        {
            'category_slug': 'pet-grooming',
            'services': [
                {
                    'name': '基础洗护套餐',
                    'description': '包含洗澡、吹干、梳毛、剪指甲、清洁耳朵等基础护理项目。',
                    'price': 68,
                    'duration': 60,
                    'applicable_pet_types': ['dog', 'cat'],
                    'includes': '洗澡、吹干、梳毛、剪指甲、清洁耳朵、挤肛门腺',
                    'requirements': '宠物需健康，无传染性疾病'
                },
                {
                    'name': '精致美容造型',
                    'description': '专业美容师为宠物打造精致造型，包含洗护、修剪、造型全套服务。',
                    'price': 158,
                    'duration': 120,
                    'applicable_pet_types': ['dog'],
                    'includes': '基础洗护、全身修剪、造型设计、足部修剪、面部修剪',
                    'requirements': '长毛犬建议提前预约，毛发打结严重可能产生额外费用'
                },
                {
                    'name': '猫咪专业洗护',
                    'description': '专为猫咪设计的洗护服务，低压力洗护环境，专业猫咪美容师操作。',
                    'price': 128,
                    'duration': 90,
                    'applicable_pet_types': ['cat'],
                    'includes': '猫咪专用洗护、吹干、梳毛、剪指甲、清洁耳朵',
                    'requirements': '猫咪需健康，攻击性强的猫咪可能需要镇静处理'
                },
                {
                    'name': 'SPA护理套餐',
                    'description': '高端宠物SPA护理，包含药浴、按摩、精油护理等，让宠物享受奢华体验。',
                    'price': 268,
                    'duration': 90,
                    'applicable_pet_types': ['dog', 'cat'],
                    'includes': '药浴、全身按摩、精油护理、足部护理、牙齿清洁',
                    'requirements': '宠物需无皮肤病，对精油无过敏反应'
                }
            ]
        },
        # 寄养类服务
        {
            'category_slug': 'pet-boarding',
            'services': [
                {
                    'name': '标准寄养（猫）',
                    'description': '独立猫房寄养，24小时监控，每日清洁消毒，让猫咪安心入住。',
                    'price': 88,
                    'duration': 1440,
                    'applicable_pet_types': ['cat'],
                    'includes': '独立猫房、猫砂、猫粮、每日清洁、24小时监控、每日照片反馈',
                    'requirements': '猫咪需疫苗齐全，无传染性疾病，自带猫粮更佳'
                },
                {
                    'name': '标准寄养（犬）',
                    'description': '宽敞犬舍寄养，每日遛弯2次，专业护理人员照顾。',
                    'price': 128,
                    'duration': 1440,
                    'applicable_pet_types': ['dog'],
                    'includes': '独立犬舍、每日遛弯2次、喂食、清洁、24小时监控',
                    'requirements': '狗狗需疫苗齐全，无攻击性，自带狗粮更佳'
                },
                {
                    'name': '豪华套房寄养',
                    'description': '超大豪华套房，24小时专人陪护，适合对寄养环境要求高的宠物。',
                    'price': 298,
                    'duration': 1440,
                    'applicable_pet_types': ['dog', 'cat'],
                    'includes': '豪华套房、24小时专人陪护、定制饮食、每日视频、专属玩具',
                    'requirements': '需提前预约，提供宠物生活习惯说明'
                }
            ]
        },
        # 训练类服务
        {
            'category_slug': 'pet-training',
            'services': [
                {
                    'name': '基础服从训练',
                    'description': '教授坐下、握手、等待、召回等基础指令，培养良好行为习惯。',
                    'price': 168,
                    'duration': 60,
                    'applicable_pet_types': ['dog'],
                    'includes': '基础指令训练、行为纠正、训练指导',
                    'requirements': '狗狗需疫苗齐全，年龄在3个月以上'
                },
                {
                    'name': '行为矫正课程',
                    'description': '针对吠叫、咬人、分离焦虑等行为问题进行专业矫正。',
                    'price': 268,
                    'duration': 90,
                    'applicable_pet_types': ['dog', 'cat'],
                    'includes': '行为评估、矫正方案制定、一对一训练',
                    'requirements': '需提前预约行为评估，严重行为问题可能需要多次课程'
                }
            ]
        },
        # 摄影类服务
        {
            'category_slug': 'pet-photography',
            'services': [
                {
                    'name': '宠物写真套餐',
                    'description': '专业宠物摄影，精美布景，记录宠物可爱瞬间。',
                    'price': 368,
                    'duration': 90,
                    'applicable_pet_types': ['dog', 'cat', 'rabbit', 'bird'],
                    'includes': '专业摄影、2套服装造型、10张精修照片、电子相册',
                    'requirements': '宠物需性格温顺，配合度高的宠物效果更佳'
                },
                {
                    'name': '人宠合影套餐',
                    'description': '记录您与宠物的温馨时刻，专业摄影师指导拍摄。',
                    'price': 568,
                    'duration': 120,
                    'applicable_pet_types': ['dog', 'cat'],
                    'includes': '专业摄影、3套造型、15张精修照片、精美相册一本',
                    'requirements': '建议提前预约，可自带服装道具'
                }
            ]
        }
    ]
    
    # 创建服务
    total_created = 0
    for category_data in all_services:
        category_slug = category_data['category_slug']
        services = category_data['services']
        
        # 获取分类
        category = ServiceCategory.objects.filter(slug=category_slug).first()
        if not category:
            print(f"  跳过: 分类 '{category_slug}' 不存在")
            continue
        
        print(f"\n【{category.name}】")
        for service_data in services:
            # 检查服务是否已存在
            existing = Service.objects.filter(
                name=service_data['name'],
                provider=provider
            ).first()
            
            if existing:
                print(f"  已存在: {service_data['name']}")
                continue
            
            # 创建服务
            service = Service.objects.create(
                category=category,
                provider=provider,
                name=service_data['name'],
                description=service_data['description'],
                price=service_data['price'],
                duration=service_data['duration'],
                applicable_pet_types=service_data['applicable_pet_types'],
                includes=service_data.get('includes', ''),
                requirements=service_data.get('requirements', ''),
                status=Service.Status.ACTIVE,
                is_featured=True
            )
            print(f"  ✓ 创建: {service.name} - ¥{service.price}")
            total_created += 1
    
    return total_created


def main():
    print("=" * 60)
    print("初始化服务项目数据")
    print("=" * 60)
    
    total = create_sample_services()
    
    print("\n" + "=" * 60)
    print(f"数据初始化完成！共创建 {total} 个服务")
    print("=" * 60)


if __name__ == '__main__':
    main()
