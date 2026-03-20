"""
用户认证与账户管理 - 中间件
"""

from django.shortcuts import redirect
from django.contrib import messages
from django.urls import resolve


class RoleMiddleware:
    """
    角色权限中间件
    根据用户角色控制访问权限
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        """处理请求"""
        # 定义各角色专属URL前缀
        admin_urls = ['/admin/']
        provider_urls = ['/services/create/', '/services/my/', '/orders/provider/']
        
        # 获取当前路径
        path = request.path
        
        # 检查是否需要权限控制
        if request.user.is_authenticated:
            # 检查管理员权限
            if any(path.startswith(url) for url in admin_urls):
                if not request.user.is_admin:
                    messages.error(request, '您没有权限访问该页面')
                    return redirect('dashboard:home')
            
            # 检查服务商权限
            if any(path.startswith(url) for url in provider_urls):
                if not request.user.is_provider:
                    messages.error(request, '该功能仅限服务商使用')
                    return redirect('dashboard:home')
        
        response = self.get_response(request)
        return response
