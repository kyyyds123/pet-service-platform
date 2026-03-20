"""
仪表盘/首页 - 视图函数
"""

from django.shortcuts import render
from django.views.generic import View
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

from .models import Banner, SiteConfig


class HomeView(View):
    """
    首页视图
    根据用户登录状态和角色显示不同界面
    """
    
    template_name = 'dashboard/home.html'
    
    def get(self, request):
        """显示首页"""
        context = {}
        
        if not request.user.is_authenticated:
            # 未登录用户 - 显示登录/注册界面
            site_config = SiteConfig.get_config()
            context['site_config'] = site_config
            
        elif request.user.is_pet_owner:
            # 宠物主人 - 显示宠物主人首页
            from apps.services.models import Service
            from apps.pets.models import Pet
            
            # 获取推荐服务
            context['featured_services'] = Service.objects.filter(
                status=Service.Status.ACTIVE,
                is_featured=True
            ).select_related('provider', 'category')[:6]
            
            # 获取宠物数量
            context['pet_count'] = Pet.objects.filter(
                owner=request.user, 
                is_active=True
            ).count()
            
        elif request.user.is_provider:
            # 服务商 - 显示服务商首页
            from apps.services.models import Service
            from apps.orders.models import Order, OrderStatus
            
            services = Service.objects.filter(provider=request.user)
            
            # 服务统计
            context['draft_count'] = services.filter(
                status=Service.Status.DRAFT
            ).count()
            context['pending_count'] = services.filter(
                status=Service.Status.PENDING
            ).count()
            context['active_count'] = services.filter(
                status=Service.Status.ACTIVE
            ).count()
            context['inactive_count'] = services.filter(
                status=Service.Status.INACTIVE
            ).count()
            context['rejected_count'] = services.filter(
                status=Service.Status.REJECTED
            ).count()
            
            # 订单统计
            context['new_orders'] = Order.objects.filter(
                provider=request.user,
                status=OrderStatus.PENDING
            ).count()
            context['today_orders'] = Order.objects.filter(
                provider=request.user,
                status__in=[OrderStatus.CONFIRMED, OrderStatus.IN_PROGRESS]
            ).count()
            
        elif request.user.is_admin:
            # 管理员 - 显示管理员控制台
            from apps.accounts.models import User
            from apps.services.models import Service
            from apps.orders.models import Order
            
            context['total_users'] = User.objects.count()
            context['total_providers'] = User.objects.filter(
                role='provider'
            ).count()
            context['total_pet_owners'] = User.objects.filter(
                role='pet_owner'
            ).count()
            context['total_services'] = Service.objects.count()
            context['total_orders'] = Order.objects.count()
            context['pending_count'] = Service.objects.filter(
                status=Service.Status.PENDING
            ).count()
        
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class DashboardView(View):
    """
    用户仪表盘视图
    根据用户角色显示不同的仪表盘
    """
    
    template_name = 'dashboard/dashboard.html'
    
    def get(self, request):
        """显示仪表盘"""
        user = request.user
        context = {'user': user}
        
        if user.is_pet_owner:
            # 宠物主人仪表盘数据
            from apps.pets.models import Pet
            from apps.orders.models import Order, OrderStatus
            
            context['pet_count'] = Pet.objects.filter(owner=user, is_active=True).count()
            context['recent_orders'] = Order.objects.filter(
                pet_owner=user
            ).select_related('service', 'provider')[:5]
            context['pending_orders'] = Order.objects.filter(
                pet_owner=user,
                status__in=[OrderStatus.PENDING, OrderStatus.CONFIRMED]
            ).count()
            context['completed_orders'] = Order.objects.filter(
                pet_owner=user,
                status=OrderStatus.COMPLETED
            ).count()
            
        elif user.is_provider:
            # 服务商仪表盘数据
            from apps.orders.models import Order, OrderStatus
            from apps.services.models import Service
            from apps.reviews.models import Review
            
            context['service_count'] = Service.objects.filter(provider=user).count()
            context['active_service_count'] = Service.objects.filter(
                provider=user,
                status=Service.Status.ACTIVE
            ).count()
            
            context['new_orders'] = Order.objects.filter(
                provider=user,
                status=OrderStatus.PENDING
            ).count()
            context['today_orders'] = Order.objects.filter(
                provider=user,
                status__in=[OrderStatus.CONFIRMED, OrderStatus.IN_PROGRESS]
            ).count()
            context['completed_orders'] = Order.objects.filter(
                provider=user,
                status=OrderStatus.COMPLETED
            ).count()
            
            context['recent_reviews'] = Review.objects.filter(
                provider=user
            ).select_related('pet_owner', 'service')[:5]
            
            # 获取服务商资料
            from apps.accounts.models import ProviderProfile
            try:
                context['provider_profile'] = user.provider_profile
            except ProviderProfile.DoesNotExist:
                pass
        
        elif user.is_admin:
            # 管理员仪表盘数据
            from apps.accounts.models import User
            from apps.orders.models import Order
            from apps.services.models import Service
            
            context['total_users'] = User.objects.count()
            context['total_providers'] = User.objects.filter(role='provider').count()
            context['total_pet_owners'] = User.objects.filter(role='pet_owner').count()
            context['total_services'] = Service.objects.count()
            context['total_orders'] = Order.objects.count()
            context['today_orders'] = Order.objects.filter(
                created_at__date=__import__('datetime').date.today()
            ).count()
        
        return render(request, self.template_name, context)


class AboutView(View):
    """
    关于我们视图
    """
    
    template_name = 'dashboard/about.html'
    
    def get(self, request):
        """显示关于页面"""
        site_config = SiteConfig.get_config()
        return render(request, self.template_name, {'site_config': site_config})


class ContactView(View):
    """
    联系我们视图
    """
    
    template_name = 'dashboard/contact.html'
    
    def get(self, request):
        """显示联系页面"""
        site_config = SiteConfig.get_config()
        return render(request, self.template_name, {'site_config': site_config})
