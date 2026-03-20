"""
服务管理 - 视图函数
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import View, ListView, DetailView
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import Service, ServiceCategory, ServiceAvailability, ServiceFavorite, ServiceReviewHistory
from .forms import ServiceForm, ServiceAvailabilityForm, ServiceSearchForm


class ServiceListView(View):
    """
    服务列表视图
    展示所有上架的服务
    """
    
    template_name = 'services/service_list.html'
    
    def get(self, request):
        """显示服务列表"""
        services = Service.objects.filter(
            status=Service.Status.ACTIVE
        ).select_related('provider', 'category')
        
        # 搜索和筛选
        form = ServiceSearchForm(request.GET)
        if form.is_valid():
            data = form.cleaned_data
            
            # 关键词搜索
            if data.get('keyword'):
                services = services.filter(
                    Q(name__icontains=data['keyword']) |
                    Q(description__icontains=data['keyword'])
                )
            
            # 分类筛选
            if data.get('category'):
                services = services.filter(category=data['category'])
            
            # 宠物类型筛选
            if data.get('pet_type'):
                services = services.filter(
                    applicable_pet_types__contains=[data['pet_type']]
                )
            
            # 价格范围
            if data.get('min_price'):
                services = services.filter(price__gte=data['min_price'])
            if data.get('max_price'):
                services = services.filter(price__lte=data['max_price'])
            
            # 排序
            if data.get('sort_by'):
                services = services.order_by(data['sort_by'])
        
        # 获取分类列表
        categories = ServiceCategory.objects.filter(is_active=True)
        
        context = {
            'services': services,
            'categories': categories,
            'form': form,
            'featured_services': services.filter(is_featured=True)[:4]
        }
        return render(request, self.template_name, context)


class ServiceDetailView(View):
    """
    服务详情视图
    """
    
    template_name = 'services/service_detail.html'
    
    def get(self, request, pk):
        """显示服务详情"""
        service = get_object_or_404(
            Service.objects.select_related('provider', 'category'),
            pk=pk,
            status=Service.Status.ACTIVE
        )
        
        # 增加浏览次数
        service.increment_view_count()
        
        # 获取同服务商的其他服务
        provider_other_services = Service.objects.filter(
            provider=service.provider,
            status=Service.Status.ACTIVE
        ).exclude(pk=pk)[:4]
        
        # 获取相似服务
        similar_services = Service.objects.filter(
            category=service.category,
            status=Service.Status.ACTIVE
        ).exclude(pk=pk)[:4]
        
        context = {
            'service': service,
            'provider_other_services': provider_other_services,
            'similar_services': similar_services
        }
        return render(request, self.template_name, context)


# ==================== 服务商服务管理视图 ====================

@method_decorator(login_required, name='dispatch')
class MyServiceListView(View):
    """
    我的服务列表视图
    服务商管理自己的服务
    """
    
    template_name = 'services/my_service_list.html'
    
    def get(self, request):
        """显示服务商的服务列表"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        services = Service.objects.filter(
            provider=request.user
        ).select_related('category')
        
        context = {
            'services': services,
            'draft_count': services.filter(status=Service.Status.DRAFT).count(),
            'pending_count': services.filter(status=Service.Status.PENDING).count(),
            'active_count': services.filter(status=Service.Status.ACTIVE).count(),
            'inactive_count': services.filter(status=Service.Status.INACTIVE).count(),
            'rejected_count': services.filter(status=Service.Status.REJECTED).count(),
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ServiceCreateView(View):
    """
    创建服务视图
    """
    
    template_name = 'services/service_form.html'
    
    def get(self, request):
        """显示创建表单"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        form = ServiceForm()
        return render(request, self.template_name, {
            'form': form,
            'action': '创建'
        })
    
    def post(self, request):
        """处理创建请求"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save(commit=False)
            service.provider = request.user
            service.status = Service.Status.PENDING  # 新服务默认为待审核状态
            service.save()
            
            # 创建提交审核历史
            ServiceReviewHistory.objects.create(
                service=service,
                action=ServiceReviewHistory.Action.SUBMIT,
                performed_by=request.user,
                note='服务创建，提交审核'
            )
            
            messages.success(request, f'服务 "{service.name}" 已创建并提交审核，请等待管理员批准。')
            return redirect('services:my_service_list')
        
        return render(request, self.template_name, {
            'form': form,
            'action': '创建'
        })


@method_decorator(login_required, name='dispatch')
class ServiceUpdateView(View):
    """
    更新服务视图
    """
    
    template_name = 'services/service_form.html'
    
    def get(self, request, pk):
        """显示编辑表单"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk, provider=request.user)
        form = ServiceForm(instance=service)
        return render(request, self.template_name, {
            'form': form,
            'service': service,
            'action': '编辑'
        })
    
    def post(self, request, pk):
        """处理更新请求"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk, provider=request.user)
        form = ServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, f'服务 "{service.name}" 更新成功！')
            return redirect('services:my_service_list')
        
        return render(request, self.template_name, {
            'form': form,
            'service': service,
            'action': '编辑'
        })


@method_decorator(login_required, name='dispatch')
class ServiceDeleteView(View):
    """
    删除服务视图
    """
    
    template_name = 'services/service_confirm_delete.html'
    
    def get(self, request, pk):
        """显示确认删除页面"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk, provider=request.user)
        return render(request, self.template_name, {'service': service})
    
    def post(self, request, pk):
        """处理删除请求"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk, provider=request.user)
        service_name = service.name
        service.delete()
        messages.success(request, f'服务 "{service_name}" 已删除。')
        return redirect('services:my_service_list')


@method_decorator(login_required, name='dispatch')
class ServiceToggleStatusView(View):
    """
    切换服务状态视图
    """
    
    def post(self, request, pk):
        """切换服务上下架状态"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk, provider=request.user)
        
        if service.status == Service.Status.ACTIVE:
            service.status = Service.Status.INACTIVE
            messages.success(request, f'服务 "{service.name}" 已下架')
        else:
            service.status = Service.Status.ACTIVE
            messages.success(request, f'服务 "{service.name}" 已上架')
        
        service.save()
        return redirect('services:my_service_list')


@method_decorator(login_required, name='dispatch')
class ServiceWithdrawView(View):
    """
    服务商撤销审核视图
    将待审核状态的服务撤回为草稿状态
    """
    
    def post(self, request, pk):
        """撤销审核"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk, provider=request.user)
        
        # 只有待审核状态的服务可以撤销
        if service.status != Service.Status.PENDING:
            messages.error(request, '只有待审核状态的服务可以撤销')
            return redirect('services:my_service_list')
        
        service.status = Service.Status.DRAFT
        service.save()
        
        # 记录操作历史
        ServiceReviewHistory.objects.create(
            service=service,
            action=ServiceReviewHistory.Action.DEACTIVATE,
            performed_by=request.user,
            note='服务商撤销审核，退回草稿状态'
        )
        
        messages.success(request, f'服务 "{service.name}" 已撤销审核，退回草稿状态，您可以继续编辑')
        return redirect('services:my_service_list')


@method_decorator(login_required, name='dispatch')
class ServiceSubmitView(View):
    """
    服务商提交审核视图
    将草稿状态的服务提交审核
    """
    
    def post(self, request, pk):
        """提交审核"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk, provider=request.user)
        
        # 只有草稿或被拒绝状态的服务可以提交审核
        if service.status not in [Service.Status.DRAFT, Service.Status.REJECTED]:
            messages.error(request, '当前状态的服务不能提交审核')
            return redirect('services:my_service_list')
        
        service.status = Service.Status.PENDING
        service.save()
        
        # 记录操作历史
        ServiceReviewHistory.objects.create(
            service=service,
            action=ServiceReviewHistory.Action.SUBMIT,
            performed_by=request.user,
            note='服务商提交审核'
        )
        
        messages.success(request, f'服务 "{service.name}" 已提交审核，请等待管理员审核')
        return redirect('services:my_service_list')


# ==================== 服务时间设置视图 ====================

@method_decorator(login_required, name='dispatch')
class AvailabilityListView(View):
    """
    服务时间列表视图
    """
    
    template_name = 'services/availability_list.html'
    
    def get(self, request):
        """显示服务时间列表"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        availabilities = ServiceAvailability.objects.filter(
            provider=request.user
        ).order_by('weekday', 'start_time')
        
        context = {
            'availabilities': availabilities
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class AvailabilityCreateView(View):
    """
    创建服务时间视图
    """
    
    template_name = 'services/availability_form.html'
    
    def get(self, request):
        """显示创建表单"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        form = ServiceAvailabilityForm()
        return render(request, self.template_name, {
            'form': form,
            'action': '添加'
        })
    
    def post(self, request):
        """处理创建请求"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        form = ServiceAvailabilityForm(request.POST)
        if form.is_valid():
            availability = form.save(commit=False)
            availability.provider = request.user
            availability.save()
            
            messages.success(request, '服务时间添加成功！')
            return redirect('services:availability_list')
        
        return render(request, self.template_name, {
            'form': form,
            'action': '添加'
        })


@method_decorator(login_required, name='dispatch')
class AvailabilityDeleteView(View):
    """
    删除服务时间视图
    """
    
    def post(self, request, pk):
        """处理删除请求"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        availability = get_object_or_404(
            ServiceAvailability,
            pk=pk,
            provider=request.user
        )
        availability.delete()
        messages.success(request, '服务时间已删除')
        return redirect('services:availability_list')


# ==================== 分类浏览视图 ====================

class CategoryListView(View):
    """
    服务分类列表视图
    """
    
    template_name = 'services/category_list.html'
    
    def get(self, request):
        """显示所有分类"""
        categories = ServiceCategory.objects.filter(is_active=True)
        
        # 获取每个分类下的服务数量
        for category in categories:
            category.service_count = Service.objects.filter(
                category=category,
                status=Service.Status.ACTIVE
            ).count()
        
        context = {
            'categories': categories
        }
        return render(request, self.template_name, context)


class CategoryDetailView(View):
    """
    分类详情视图
    显示特定分类下的所有服务
    """
    
    template_name = 'services/category_detail.html'
    
    def get(self, request, slug):
        """显示分类详情"""
        category = get_object_or_404(
            ServiceCategory,
            slug=slug,
            is_active=True
        )
        
        services = Service.objects.filter(
            category=category,
            status=Service.Status.ACTIVE
        ).select_related('provider')
        
        context = {
            'category': category,
            'services': services
        }
        return render(request, self.template_name, context)


# ==================== 服务收藏视图 ====================

@method_decorator(login_required, name='dispatch')
class ServiceFavoriteView(View):
    """
    服务收藏/取消收藏视图
    """
    
    def post(self, request, pk):
        """处理收藏/取消收藏请求"""
        service = get_object_or_404(Service, pk=pk, status=Service.Status.ACTIVE)
        
        favorite, created = ServiceFavorite.objects.get_or_create(
            user=request.user,
            service=service
        )
        
        if created:
            messages.success(request, f'已收藏服务 "{service.name}"')
        else:
            favorite.delete()
            messages.success(request, f'已取消收藏服务 "{service.name}"')
        
        # 获取next参数，跳转到之前访问的页面
        next_url = request.GET.get('next')
        if next_url:
            return redirect(next_url)
        return redirect('services:service_detail', pk=pk)


@method_decorator(login_required, name='dispatch')
class MyFavoritesView(View):
    """
    我的收藏列表视图
    """
    
    template_name = 'services/my_favorites.html'
    
    def get(self, request):
        """显示用户收藏的服务列表"""
        favorites = ServiceFavorite.objects.filter(
            user=request.user
        ).select_related('service', 'service__category', 'service__provider')
        
        context = {
            'favorites': favorites
        }
        return render(request, self.template_name, context)


# ==================== 管理员审核视图 ====================

@method_decorator(login_required, name='dispatch')
class AdminServiceReviewView(View):
    """
    管理员服务审核视图
    """
    
    template_name = 'services/admin_service_review.html'
    
    def get(self, request):
        """显示待审核服务列表"""
        if not request.user.is_admin:
            messages.error(request, '该功能仅限管理员使用')
            return redirect('dashboard:home')
        
        # 获取筛选参数
        status = request.GET.get('status', Service.Status.PENDING)
        
        services = Service.objects.filter(
            status=status
        ).select_related('provider', 'category').order_by('-created_at')
        
        # 统计
        pending_count = Service.objects.filter(status=Service.Status.PENDING).count()
        approved_count = Service.objects.filter(status=Service.Status.ACTIVE).count()
        rejected_count = Service.objects.filter(status=Service.Status.REJECTED).count()
        
        context = {
            'services': services,
            'current_status': status,
            'pending_count': pending_count,
            'approved_count': approved_count,
            'rejected_count': rejected_count,
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class AdminServiceReviewActionView(View):
    """
    管理员服务审核操作视图
    """
    
    def post(self, request, pk):
        """处理审核操作"""
        if not request.user.is_admin:
            messages.error(request, '该功能仅限管理员使用')
            return redirect('dashboard:home')
        
        service = get_object_or_404(Service, pk=pk)
        action = request.POST.get('action')
        note = request.POST.get('note', '')
        
        from django.utils import timezone
        
        if action == 'approve':
            service.status = Service.Status.ACTIVE
            service.reviewed_by = request.user
            service.reviewed_at = timezone.now()
            service.review_note = note
            service.save()
            
            # 创建审核历史
            ServiceReviewHistory.objects.create(
                service=service,
                action=ServiceReviewHistory.Action.APPROVE,
                performed_by=request.user,
                note=note or '审核通过'
            )
            
            messages.success(request, f'服务 "{service.name}" 已通过审核')
            
        elif action == 'reject':
            service.status = Service.Status.REJECTED
            service.reviewed_by = request.user
            service.reviewed_at = timezone.now()
            service.review_note = note
            service.save()
            
            ServiceReviewHistory.objects.create(
                service=service,
                action=ServiceReviewHistory.Action.REJECT,
                performed_by=request.user,
                note=note or '审核拒绝'
            )
            
            messages.success(request, f'服务 "{service.name}" 已被拒绝')
        
        return redirect('services:admin_service_review')
