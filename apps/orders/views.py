"""
订单管理 - 视图函数
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import View
from django.utils.decorators import method_decorator
from django.utils import timezone

from .models import Order, OrderStatus, OrderStatusHistory
from .forms import OrderCreateForm, OrderStatusUpdateForm, ProviderNotesForm


@method_decorator(login_required, name='dispatch')
class MyOrderListView(View):
    """
    我的订单列表视图（宠物主人）
    """
    
    template_name = 'orders/my_order_list.html'
    
    def get(self, request):
        """显示订单列表"""
        orders = Order.objects.filter(
            pet_owner=request.user
        ).select_related('service', 'provider', 'pet')
        
        # 按状态筛选
        status = request.GET.get('status')
        if status:
            orders = orders.filter(status=status)
        
        context = {
            'orders': orders,
            'status_choices': OrderStatus.choices,
            'current_status': status
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ProviderOrderListView(View):
    """
    服务商订单列表视图
    """
    
    template_name = 'orders/provider_order_list.html'
    
    def get(self, request):
        """显示服务商的订单列表"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        orders = Order.objects.filter(
            provider=request.user
        ).select_related('service', 'pet_owner', 'pet')
        
        # 按状态筛选
        status = request.GET.get('status')
        if status:
            orders = orders.filter(status=status)
        
        context = {
            'orders': orders,
            'status_choices': OrderStatus.choices,
            'current_status': status
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class OrderCreateView(View):
    """
    创建订单视图
    """
    
    template_name = 'orders/order_create.html'
    
    def get(self, request, service_pk):
        """显示创建订单表单"""
        from apps.services.models import Service
        service = get_object_or_404(
            Service,
            pk=service_pk,
            status=Service.Status.ACTIVE
        )
        
        form = OrderCreateForm(user=request.user, service=service)
        
        context = {
            'form': form,
            'service': service
        }
        return render(request, self.template_name, context)
    
    def post(self, request, service_pk):
        """处理创建订单请求"""
        from apps.services.models import Service
        service = get_object_or_404(
            Service,
            pk=service_pk,
            status=Service.Status.ACTIVE
        )
        
        form = OrderCreateForm(request.user, service, request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.pet_owner = request.user
            order.provider = service.provider
            order.service = service
            order.service_price = service.price
            order.total_amount = service.price
            order.save()
            
            # 创建状态历史记录
            OrderStatusHistory.objects.create(
                order=order,
                old_status='',
                new_status=OrderStatus.PENDING,
                changed_by=request.user,
                remarks='订单创建'
            )
            
            messages.success(request, '订单提交成功，等待服务商确认！')
            return redirect('orders:my_order_list')
        
        context = {
            'form': form,
            'service': service
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class OrderDetailView(View):
    """
    订单详情视图
    """
    
    template_name = 'orders/order_detail.html'
    
    def get(self, request, pk):
        """显示订单详情"""
        order = get_object_or_404(
            Order.objects.select_related('service', 'pet_owner', 'provider', 'pet'),
            pk=pk
        )
        
        # 检查权限
        if request.user != order.pet_owner and request.user != order.provider:
            messages.error(request, '您没有权限查看此订单')
            return redirect('dashboard:home')
        
        # 获取状态历史
        status_history = order.status_history.all()
        
        context = {
            'order': order,
            'status_history': status_history,
            'is_pet_owner': request.user == order.pet_owner,
            'is_provider': request.user == order.provider
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class OrderStatusUpdateView(View):
    """
    更新订单状态视图
    """
    
    def post(self, request, pk):
        """处理状态更新"""
        order = get_object_or_404(Order, pk=pk)
        
        # 检查权限
        if request.user != order.provider and request.user != order.pet_owner:
            messages.error(request, '您没有权限操作此订单')
            return redirect('orders:order_detail', pk=pk)
        
        form = OrderStatusUpdateForm(request.POST)
        if form.is_valid():
            new_status = form.cleaned_data['status']
            remarks = form.cleaned_data['remarks']
            old_status = order.status
            
            # 验证状态转换
            valid_transition = self._validate_status_transition(
                request.user, order, old_status, new_status
            )
            
            if not valid_transition:
                messages.error(request, '无效的状态转换')
                return redirect('orders:order_detail', pk=pk)
            
            # 更新订单状态
            order.status = new_status
            
            # 更新时间戳
            if new_status == OrderStatus.CONFIRMED:
                order.confirmed_at = timezone.now()
            elif new_status == OrderStatus.IN_PROGRESS:
                order.started_at = timezone.now()
            elif new_status == OrderStatus.COMPLETED:
                order.completed_at = timezone.now()
            elif new_status == OrderStatus.CANCELLED:
                order.cancelled_at = timezone.now()
            
            order.save()
            
            # 创建状态历史
            OrderStatusHistory.objects.create(
                order=order,
                old_status=old_status,
                new_status=new_status,
                changed_by=request.user,
                remarks=remarks
            )
            
            messages.success(request, f'订单状态已更新为：{order.get_status_display()}')
            
            # 更新统计
            if new_status == OrderStatus.COMPLETED:
                self._update_statistics(order)
        
        return redirect('orders:order_detail', pk=pk)
    
    def _validate_status_transition(self, user, order, old_status, new_status):
        """验证状态转换是否合法"""
        # 宠物主人只能取消待确认或已确认的订单
        if user == order.pet_owner:
            return new_status == OrderStatus.CANCELLED and old_status in [
                OrderStatus.PENDING, OrderStatus.CONFIRMED
            ]
        
        # 服务商可以确认、开始、完成或取消订单
        if user == order.provider:
            valid_transitions = {
                OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
                OrderStatus.CONFIRMED: [OrderStatus.IN_PROGRESS, OrderStatus.CANCELLED],
                OrderStatus.IN_PROGRESS: [OrderStatus.COMPLETED],
            }
            return new_status in valid_transitions.get(old_status, [])
        
        return False
    
    def _update_statistics(self, order):
        """更新统计数据"""
        # 更新服务商统计
        if hasattr(order.provider, 'provider_profile'):
            profile = order.provider.provider_profile
            profile.completed_orders += 1
            profile.save()
        
        # 更新宠物主人统计
        if hasattr(order.pet_owner, 'pet_owner_profile'):
            profile = order.pet_owner.pet_owner_profile
            profile.total_orders += 1
            profile.save()
        
        # 更新服务订单数
        if order.service:
            order.service.order_count += 1
            order.service.save()


@method_decorator(login_required, name='dispatch')
class OrderCancelView(View):
    """
    取消订单视图
    """
    
    def post(self, request, pk):
        """处理取消订单"""
        order = get_object_or_404(Order, pk=pk)
        
        # 检查权限
        if request.user != order.pet_owner and request.user != order.provider:
            messages.error(request, '您没有权限取消此订单')
            return redirect('orders:order_detail', pk=pk)
        
        # 检查是否可以取消
        if not order.can_cancel():
            messages.error(request, '当前订单状态无法取消')
            return redirect('orders:order_detail', pk=pk)
        
        old_status = order.status
        order.status = OrderStatus.CANCELLED
        order.cancelled_at = timezone.now()
        order.save()
        
        # 创建状态历史
        OrderStatusHistory.objects.create(
            order=order,
            old_status=old_status,
            new_status=OrderStatus.CANCELLED,
            changed_by=request.user,
            remarks='订单取消'
        )
        
        messages.success(request, '订单已取消')
        return redirect('orders:order_detail', pk=pk)


@method_decorator(login_required, name='dispatch')
class ProviderNotesUpdateView(View):
    """
    更新服务商备注视图
    """
    
    def post(self, request, pk):
        """处理备注更新"""
        order = get_object_or_404(Order, pk=pk)
        
        if request.user != order.provider:
            messages.error(request, '您没有权限编辑此订单')
            return redirect('orders:order_detail', pk=pk)
        
        form = ProviderNotesForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, '备注已更新')
        
        return redirect('orders:order_detail', pk=pk)
