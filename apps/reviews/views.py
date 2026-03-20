"""
评价系统 - 视图函数
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import View, ListView
from django.utils.decorators import method_decorator
from django.utils import timezone

from .models import Review, ReviewHelpful
from .forms import ReviewForm, ProviderReplyForm
from apps.orders.models import Order, OrderStatus


class ReviewListView(View):
    """
    评价列表视图
    显示服务商的所有评价
    """
    
    template_name = 'reviews/review_list.html'
    
    def get(self, request, provider_pk):
        """显示评价列表"""
        from apps.accounts.models import User
        provider = get_object_or_404(User, pk=provider_pk, role='provider')
        
        reviews = Review.objects.filter(
            provider=provider,
            is_visible=True
        ).select_related('pet_owner', 'service')
        
        # 计算评分统计
        from django.db.models import Avg, Count
        stats = reviews.aggregate(
            avg_rating=Avg('rating'),
            total_count=Count('id')
        )
        
        # 各星级数量
        rating_counts = {}
        for rating in range(5, 0, -1):
            rating_counts[rating] = reviews.filter(rating=rating).count()
        
        context = {
            'provider': provider,
            'reviews': reviews,
            'stats': stats,
            'rating_counts': rating_counts
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ReviewCreateView(View):
    """
    创建评价视图
    """
    
    template_name = 'reviews/review_form.html'
    
    def get(self, request, order_pk):
        """显示评价表单"""
        order = get_object_or_404(
            Order.objects.select_related('service', 'provider'),
            pk=order_pk,
            pet_owner=request.user
        )
        
        # 检查订单是否可以评价
        if not order.can_review():
            messages.error(request, '该订单暂时无法评价')
            return redirect('orders:order_detail', pk=order.pk)
        
        # 检查是否已评价
        if hasattr(order, 'review'):
            messages.info(request, '您已对该订单进行过评价')
            return redirect('reviews:review_detail', pk=order.review.pk)
        
        form = ReviewForm()
        return render(request, self.template_name, {
            'form': form,
            'order': order
        })
    
    def post(self, request, order_pk):
        """处理评价提交"""
        order = get_object_or_404(
            Order.objects.select_related('service', 'provider'),
            pk=order_pk,
            pet_owner=request.user
        )
        
        if not order.can_review():
            messages.error(request, '该订单暂时无法评价')
            return redirect('orders:order_detail', pk=order.pk)
        
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.order = order
            review.pet_owner = request.user
            review.provider = order.provider
            review.service = order.service
            review.save()
            
            messages.success(request, '评价提交成功！')
            return redirect('orders:my_order_list')
        
        return render(request, self.template_name, {
            'form': form,
            'order': order
        })


class ReviewDetailView(View):
    """
    评价详情视图
    """
    
    template_name = 'reviews/review_detail.html'
    
    def get(self, request, pk):
        """显示评价详情"""
        review = get_object_or_404(
            Review.objects.select_related('pet_owner', 'provider', 'service', 'order'),
            pk=pk,
            is_visible=True
        )
        
        context = {
            'review': review,
            'is_provider': request.user == review.provider
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ProviderReplyView(View):
    """
    商家回复视图
    """
    
    def post(self, request, pk):
        """处理商家回复"""
        review = get_object_or_404(Review, pk=pk)
        
        # 检查权限
        if request.user != review.provider:
            messages.error(request, '您没有权限回复此评价')
            return redirect('reviews:review_detail', pk=pk)
        
        form = ProviderReplyForm(request.POST, instance=review)
        if form.is_valid():
            review = form.save(commit=False)
            review.replied_at = timezone.now()
            review.save()
            messages.success(request, '回复成功！')
        
        return redirect('reviews:review_detail', pk=pk)


@method_decorator(login_required, name='dispatch')
class ReviewHelpfulView(View):
    """
    标记评价有用视图
    """
    
    def post(self, request, pk):
        """处理有用标记"""
        review = get_object_or_404(Review, pk=pk, is_visible=True)
        
        # 检查是否已标记
        if ReviewHelpful.objects.filter(review=review, user=request.user).exists():
            messages.info(request, '您已标记过该评价')
        else:
            ReviewHelpful.objects.create(review=review, user=request.user)
            review.helpful_count += 1
            review.save()
            messages.success(request, '感谢您的反馈！')
        
        return redirect('reviews:review_detail', pk=pk)


@method_decorator(login_required, name='dispatch')
class MyReviewsView(View):
    """
    我的评价视图（宠物主人）
    """
    
    template_name = 'reviews/my_reviews.html'
    
    def get(self, request):
        """显示我的评价列表"""
        reviews = Review.objects.filter(
            pet_owner=request.user
        ).select_related('provider', 'service')
        
        context = {
            'reviews': reviews
        }
        return render(request, self.template_name, context)


@method_decorator(login_required, name='dispatch')
class ProviderReviewsView(View):
    """
    收到的评价视图（服务商）
    """
    
    template_name = 'reviews/provider_reviews.html'
    
    def get(self, request):
        """显示收到的评价列表"""
        if not request.user.is_provider:
            messages.error(request, '该功能仅限服务商使用')
            return redirect('dashboard:home')
        
        reviews = Review.objects.filter(
            provider=request.user
        ).select_related('pet_owner', 'service')
        
        # 计算统计
        from django.db.models import Avg, Count
        stats = reviews.aggregate(
            avg_rating=Avg('rating'),
            total_count=Count('id')
        )
        
        # 各星级数量
        rating_counts = {}
        for rating in range(5, 0, -1):
            rating_counts[rating] = reviews.filter(rating=rating).count()
        
        context = {
            'reviews': reviews,
            'stats': stats,
            'rating_counts': rating_counts
        }
        return render(request, self.template_name, context)
