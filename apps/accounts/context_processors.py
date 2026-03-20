"""
用户认证上下文处理器
提供模板中使用的用户相关变量
"""


def user_roles(request):
    """
    添加用户角色信息到模板上下文
    """
    context = {
        'is_authenticated': False,
        'is_pet_owner': False,
        'is_provider': False,
        'is_admin': False,
        'user_role_display': '',
    }
    
    if request.user.is_authenticated:
        context['is_authenticated'] = True
        
        if request.user.is_pet_owner:
            context['is_pet_owner'] = True
            context['user_role_display'] = '宠物主人'
        elif request.user.is_provider:
            context['is_provider'] = True
            context['user_role_display'] = '服务商'
        elif request.user.is_admin:
            context['is_admin'] = True
            context['user_role_display'] = '管理员'
        else:
            context['user_role_display'] = '用户'
    
    return context
