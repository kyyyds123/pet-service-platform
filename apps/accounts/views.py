"""
用户认证与账户管理 - 视图函数
包含用户注册、登录、登出、资料管理等视图
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import View, UpdateView
from django.urls import reverse_lazy, reverse
from django.utils.decorators import method_decorator
from django.http import JsonResponse

from .models import User, ProviderProfile, PetOwnerProfile, UserRole, ProviderApplication, ProviderApplicationStatus, ProviderReviewLog
from .forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm,
    ProviderProfileForm, PetOwnerProfileForm, UserPasswordChangeForm,
    PasswordResetForm, ProviderApplicationForm, ProviderApplicationReviewForm
)


class RegisterView(View):
    """
    用户注册视图
    支持宠物主人和服务商注册
    """
    
    template_name = 'accounts/register.html'
    
    def get(self, request):
        """显示注册表单"""
        if request.user.is_authenticated:
            return redirect('dashboard:home')
        form = UserRegistrationForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        """处理注册请求"""
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data['role']
            user.save()
            
            # 根据角色创建对应的资料
            if user.role == UserRole.PROVIDER:
                ProviderProfile.objects.create(user=user, company_name=f"{user.username}的店铺")
            else:
                PetOwnerProfile.objects.create(user=user)
            
            # 自动登录
            login(request, user)
            messages.success(request, f'欢迎加入，{user.username}！注册成功。')
            return redirect('dashboard:home')
        
        return render(request, self.template_name, {'form': form})


class LoginView(View):
    """
    用户登录视图
    """
    
    template_name = 'accounts/login.html'
    
    def get(self, request):
        """显示登录表单"""
        if request.user.is_authenticated:
            return redirect('dashboard:home')
        form = UserLoginForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        """处理登录请求"""
        form = UserLoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            
            if user is not None:
                login(request, user)
                messages.success(request, f'欢迎回来，{user.username}！')
                
                # 获取next参数，跳转到之前访问的页面
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                return redirect('dashboard:home')
        
        messages.error(request, '用户名或密码不正确，请重试。')
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """
    用户登出视图
    """
    
    @method_decorator(login_required)
    def get(self, request):
        """处理登出请求"""
        logout(request)
        messages.success(request, '您已成功退出登录。')
        return redirect('dashboard:home')


@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    """
    用户资料视图
    显示用户基本信息和角色特定资料
    """
    
    template_name = 'accounts/profile.html'
    
    def get(self, request):
        """显示用户资料"""
        user = request.user
        context = {'user': user}
        
        # 根据角色获取额外资料
        if user.is_provider:
            profile, _ = ProviderProfile.objects.get_or_create(
                user=user,
                defaults={'company_name': f"{user.username}的店铺"}
            )
            context['provider_profile'] = profile
        elif user.is_pet_owner:
            profile, _ = PetOwnerProfile.objects.get_or_create(user=user)
            context['pet_owner_profile'] = profile
        
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ProfileEditView(View):
    """
    用户资料编辑视图
    """
    
    template_name = 'accounts/profile_edit.html'
    
    def get(self, request):
        """显示编辑表单"""
        user = request.user
        user_form = UserProfileForm(instance=user)
        
        context = {
            'user_form': user_form,
            'user': user
        }
        
        # 根据角色添加特定表单
        if user.is_provider:
            profile, _ = ProviderProfile.objects.get_or_create(
                user=user,
                defaults={'company_name': f"{user.username}的店铺"}
            )
            context['profile_form'] = ProviderProfileForm(instance=profile)
        elif user.is_pet_owner:
            profile, _ = PetOwnerProfile.objects.get_or_create(user=user)
            context['profile_form'] = PetOwnerProfileForm(instance=profile)
        
        return render(request, self.template_name, context)
    
    def post(self, request):
        """处理编辑请求"""
        user = request.user
        user_form = UserProfileForm(request.POST, request.FILES, instance=user)
        
        context = {
            'user_form': user_form,
            'user': user
        }
        
        profile_form = None
        if user.is_provider:
            profile, _ = ProviderProfile.objects.get_or_create(
                user=user,
                defaults={'company_name': f"{user.username}的店铺"}
            )
            profile_form = ProviderProfileForm(request.POST, instance=profile)
            context['profile_form'] = profile_form
        elif user.is_pet_owner:
            profile, _ = PetOwnerProfile.objects.get_or_create(user=user)
            profile_form = PetOwnerProfileForm(request.POST, instance=profile)
            context['profile_form'] = profile_form
        
        # 验证所有表单
        forms_valid = user_form.is_valid()
        if profile_form:
            forms_valid = forms_valid and profile_form.is_valid()
        
        if forms_valid:
            user_form.save()
            if profile_form:
                profile_form.save()
            messages.success(request, '资料更新成功！')
            return redirect('accounts:profile')
        
        messages.error(request, '请检查表单中的错误。')
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class PasswordChangeView(View):
    """
    密码修改视图
    """
    
    template_name = 'accounts/password_change.html'
    
    def get(self, request):
        """显示密码修改表单"""
        form = UserPasswordChangeForm(user=request.user)
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        """处理密码修改请求"""
        form = UserPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '密码修改成功，请使用新密码重新登录。')
            return redirect('accounts:login')
        
        return render(request, self.template_name, {'form': form})


class PasswordResetView(View):
    """
    忘记密码视图
    输入用户名即可重置密码
    """
    
    template_name = 'accounts/password_reset.html'
    
    def get(self, request):
        """显示忘记密码表单"""
        form = PasswordResetForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        """处理密码重置请求"""
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '密码重置成功，请使用新密码登录。')
            return redirect('accounts:login')
        
        return render(request, self.template_name, {'form': form})


@method_decorator(login_required, name='dispatch')
class ProviderListView(View):
    """
    服务商列表视图
    供宠物主人浏览服务商
    """
    
    template_name = 'accounts/provider_list.html'
    
    def get(self, request):
        """显示服务商列表"""
        providers = ProviderProfile.objects.filter(
            is_approved=True
        ).select_related('user').prefetch_related('service_types')
        
        # 筛选功能
        service_type = request.GET.get('service_type')
        if service_type:
            providers = providers.filter(service_types__id=service_type)
        
        # 排序
        sort_by = request.GET.get('sort', 'rating')
        if sort_by == 'rating':
            providers = providers.order_by('-rating', '-completed_orders')
        elif sort_by == 'orders':
            providers = providers.order_by('-completed_orders')
        elif sort_by == 'newest':
            providers = providers.order_by('-created_at')
        
        from apps.services.models import ServiceCategory
        categories = ServiceCategory.objects.all()
        
        context = {
            'providers': providers,
            'categories': categories,
            'current_sort': sort_by
        }
        return render(request, self.template_name, context)


class ProviderDetailView(View):
    """
    服务商详情视图
    """
    
    template_name = 'accounts/provider_detail.html'
    
    def get(self, request, pk):
        """显示服务商详情"""
        provider = get_object_or_404(
            ProviderProfile.objects.select_related('user').prefetch_related('service_types'),
            pk=pk,
            is_approved=True
        )
        
        # 获取服务商的服务列表
        from apps.services.models import Service
        services = Service.objects.filter(
            provider=provider.user,
            is_active=True
        )
        
        # 获取评价
        from apps.reviews.models import Review
        reviews = Review.objects.filter(
            order__service__provider=provider.user
        ).select_related('order__pet_owner', 'order__service')[:10]
        
        context = {
            'provider': provider,
            'services': services,
            'reviews': reviews
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ProviderApplicationView(View):
    """
    服务商申请视图
    宠物主人申请成为服务商
    """
    
    template_name = 'accounts/provider_application.html'
    
    def get(self, request):
        """显示申请表单"""
        # 检查是否已经是服务商
        if request.user.is_provider:
            messages.info(request, '您已经是服务商，无需再次申请。')
            return redirect('dashboard:home')
        
        # 检查是否有待审核的申请
        pending_app = ProviderApplication.objects.filter(
            user=request.user,
            status=ProviderApplicationStatus.PENDING
        ).first()
        
        if pending_app:
            messages.info(request, '您已提交申请，正在审核中，请耐心等待。')
            return redirect('accounts:application_status')
        
        form = ProviderApplicationForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        """处理申请提交"""
        # 检查是否已经有待审核的申请
        pending_app = ProviderApplication.objects.filter(
            user=request.user,
            status=ProviderApplicationStatus.PENDING
        ).first()
        
        if pending_app:
            messages.info(request, '您已提交申请，正在审核中。')
            return redirect('accounts:application_status')
        
        form = ProviderApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            form.save_m2m()  # 保存多对多关系
            
            messages.success(request, '申请提交成功！我们会尽快审核您的申请。')
            return redirect('accounts:application_status')
        
        return render(request, self.template_name, {'form': form})


@method_decorator(login_required, name='dispatch')
class ProviderApplicationStatusView(View):
    """
    服务商申请状态视图
    查看申请状态和审核历史
    """
    
    template_name = 'accounts/provider_application_status.html'
    
    def get(self, request):
        """显示申请状态"""
        applications = ProviderApplication.objects.filter(
            user=request.user
        ).order_by('-created_at')
        
        # 获取最新的申请
        latest_app = applications.first()
        
        context = {
            'applications': applications,
            'latest_application': latest_app
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ProviderApplicationResubmitView(View):
    """
    重新提交服务商申请视图
    驳回后可以重新提交
    """
    
    template_name = 'accounts/provider_application.html'
    
    def get(self, request, pk):
        """显示重新申请表单"""
        application = get_object_or_404(
            ProviderApplication,
            pk=pk,
            user=request.user,
            status=ProviderApplicationStatus.REJECTED
        )
        
        form = ProviderApplicationForm(instance=application)
        return render(request, self.template_name, {
            'form': form,
            'is_resubmit': True,
            'application': application
        })
    
    def post(self, request, pk):
        """处理重新提交"""
        old_application = get_object_or_404(
            ProviderApplication,
            pk=pk,
            user=request.user,
            status=ProviderApplicationStatus.REJECTED
        )
        
        form = ProviderApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            # 创建新申请
            new_application = form.save(commit=False)
            new_application.user = request.user
            new_application.status = ProviderApplicationStatus.PENDING
            new_application.save()
            form.save_m2m()
            
            # 记录重新提交日志
            ProviderReviewLog.objects.create(
                application=new_application,
                reviewer=None,
                action='resubmit',
                note=f'基于申请 #{old_application.pk} 重新提交'
            )
            
            messages.success(request, '申请重新提交成功！')
            return redirect('accounts:application_status')
        
        return render(request, self.template_name, {
            'form': form,
            'is_resubmit': True,
            'application': old_application
        })


@method_decorator(login_required, name='dispatch')
class AdminProviderReviewListView(View):
    """
    管理员服务商审核列表视图
    """
    
    template_name = 'accounts/admin_provider_review.html'
    
    def dispatch(self, request, *args, **kwargs):
        """检查是否为管理员"""
        if not request.user.is_admin:
            messages.error(request, '您没有权限访问此页面。')
            return redirect('dashboard:home')
        return super().dispatch(request, *args, **kwargs)
    
    def get(self, request):
        """显示审核列表"""
        status = request.GET.get('status', 'pending')
        
        # 筛选申请
        applications = ProviderApplication.objects.all()
        
        if status == 'pending':
            applications = applications.filter(status=ProviderApplicationStatus.PENDING)
        elif status == 'approved':
            applications = applications.filter(status=ProviderApplicationStatus.APPROVED)
        elif status == 'rejected':
            applications = applications.filter(status=ProviderApplicationStatus.REJECTED)
        
        # 排序
        sort_by = request.GET.get('sort', '-created_at')
        if sort_by == 'created_at':
            applications = applications.order_by('created_at')
        elif sort_by == '-created_at':
            applications = applications.order_by('-created_at')
        
        applications = applications.select_related('user').prefetch_related('service_types')
        
        # 统计
        pending_count = ProviderApplication.objects.filter(
            status=ProviderApplicationStatus.PENDING
        ).count()
        approved_count = ProviderApplication.objects.filter(
            status=ProviderApplicationStatus.APPROVED
        ).count()
        rejected_count = ProviderApplication.objects.filter(
            status=ProviderApplicationStatus.REJECTED
        ).count()
        
        context = {
            'applications': applications,
            'current_status': status,
            'current_sort': sort_by,
            'pending_count': pending_count,
            'approved_count': approved_count,
            'rejected_count': rejected_count,
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class AdminProviderReviewDetailView(View):
    """
    管理员服务商审核详情视图
    """
    
    template_name = 'accounts/admin_provider_review_detail.html'
    
    def dispatch(self, request, *args, **kwargs):
        """检查是否为管理员"""
        if not request.user.is_admin:
            messages.error(request, '您没有权限访问此页面。')
            return redirect('dashboard:home')
        return super().dispatch(request, *args, **kwargs)
    
    def get(self, request, pk):
        """显示审核详情"""
        application = get_object_or_404(
            ProviderApplication.objects.select_related('user', 'reviewed_by')
                                      .prefetch_related('service_types', 'review_logs'),
            pk=pk
        )
        
        form = ProviderApplicationReviewForm()
        
        context = {
            'application': application,
            'form': form,
            'review_logs': application.review_logs.all()
        }
        return render(request, self.template_name, context)
    
    def post(self, request, pk):
        """处理审核操作"""
        application = get_object_or_404(
            ProviderApplication,
            pk=pk,
            status=ProviderApplicationStatus.PENDING
        )
        
        form = ProviderApplicationReviewForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']
            review_note = form.cleaned_data['review_note']
            
            if action == 'approve':
                application.approve(request.user)
                messages.success(
                    request, 
                    f'已通过 {application.company_name} 的申请，该用户已成为服务商。'
                )
            else:
                application.reject(request.user, review_note)
                messages.success(
                    request,
                    f'已驳回 {application.company_name} 的申请。'
                )
            
            return redirect('accounts:admin_provider_review')
        
        context = {
            'application': application,
            'form': form,
            'review_logs': application.review_logs.all()
        }
        return render(request, self.template_name, context)
